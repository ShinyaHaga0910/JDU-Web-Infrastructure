import { createServer } from 'node:http';
import { Readable } from 'node:stream';
import { createApp, portalExpired } from './router.mjs';
import { createGradeClient, createStatusClient } from './grade-client.mjs';
import { createSessions } from './sessions.mjs';
import { createAcceptanceHealth } from './acceptance-health.mjs';
import { createRuntimeEnv } from './secrets.mjs';
import { createEnrollmentClient } from './enrollment-client.mjs';
import { readBody } from './request-body.mjs';
import { createBootstrapEnv } from './bootstrap-artifact.mjs';
import { createCheckerClient } from './checks.mjs';
import { createTeacherClient } from './teacher-progress.mjs';
import { createPreparationEnv } from './preparation.mjs';
import { createClassroomVersionReader, createReleaseReader } from './classroom-release.mjs';

// A missing backend fails closed at request time; the server can still start
// in the closed deployment mode without credentials or an active Lab.
let getGrade, getStatus, sessions, getAcceptanceHealth, enroll, checker, getTeacher;
try { getGrade=createGradeClient(); } catch { getGrade=undefined; }
try { getStatus=createStatusClient(); } catch { getStatus=undefined; }
try { sessions=createSessions(); } catch { sessions=undefined; }
try { getAcceptanceHealth=createAcceptanceHealth(); } catch { getAcceptanceHealth=undefined; }
try { enroll=createEnrollmentClient(); } catch { enroll=undefined; }
try { checker=createCheckerClient(); } catch { checker=undefined; }
try { getTeacher=createTeacherClient(); } catch { getTeacher=undefined; }
const getRuntimeEnv=createRuntimeEnv();
const getBootstrapEnv=createBootstrapEnv();
const getPreparationEnv=createPreparationEnv();
const getLatestRelease=createReleaseReader();
const getVersion=checker && createClassroomVersionReader(checker,getLatestRelease);
const endpoint=process.env.AWS_LAMBDA_HTTP_ENDPOINT;
const address=endpoint ? new URL(endpoint.includes('://') ? endpoint : `http://${endpoint}`) : new URL(`http://127.0.0.1:${process.env.PORT||8080}`);
createServer(async (req,res) => {
  try {
    const origin=process.env.PUBLIC_ORIGIN || 'https://closed.invalid';
    const body=await readBody(req);
    const request=new Request(new URL(req.url,origin),{method:req.method,headers:req.headers,...(body===undefined?{}:{body})});
    // Static liveness remains available when the Lab's secret store is offline.
    // The acceptance endpoint independently rejects enabled deployments.
    const path=new URL(request.url).pathname;
    const expired=portalExpired(process.env);
    let env=expired || ['/healthz','/healthz/acceptance'].includes(path) ? process.env : await getRuntimeEnv();
    if (!expired && path==='/enroll' && env.PORTAL_ENROLLMENT_ENABLED==='true') {
      const bootstrap=await getBootstrapEnv();
      env={...env,PORTAL_BOOTSTRAP_TEMPLATE_URL:bootstrap.PORTAL_BOOTSTRAP_TEMPLATE_URL};
    }
    if (!expired && path==='/prepare' && env.PORTAL_PREPARATION_ENABLED==='true') {
      env={...env,PORTAL_PREPARATION_TEMPLATE_URL:(await getPreparationEnv()).PORTAL_PREPARATION_TEMPLATE_URL};
    }
    const app=createApp({env,getGrade,getStatus,sessions,getAcceptanceHealth,enroll,checker,getTeacher,getVersion,getLatestRelease});
    const result=await app(request);
    res.statusCode=result.status;
    for (const [key,value] of result.headers) if (key!=='set-cookie') res.setHeader(key,value);
    if (result.headers.getSetCookie().length) res.setHeader('Set-Cookie',result.headers.getSetCookie());
    if (result.body && req.method!=='HEAD') Readable.fromWeb(result.body).pipe(res); else res.end();
  } catch (error) {const tooLarge=error?.status===413;res.writeHead(tooLarge?413:503,{'Cache-Control':'no-store'});res.end(tooLarge?'Payload too large':'Unavailable');}
}).listen(Number(address.port||80),address.hostname);
