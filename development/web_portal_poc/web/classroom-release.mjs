const releaseUrl='https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/classroom-release.json';
export const isClassroomVersion=value=>typeof value==='string' && /^v[0-9]{1,3}(?:\.[0-9]{1,3}){1,2}$/.test(value);

export function compareClassroomVersions(left,right) {
  const parts=value=>value.slice(1).split('.').map(Number);
  const [major,minor,patch=0]=parts(left);
  const [otherMajor,otherMinor,otherPatch=0]=parts(right);
  return major-otherMajor || minor-otherMinor || patch-otherPatch;
}

// This reader runs on the teacher portal. It sends no account or Lab data to
// GitHub and shares each refresh among requests to the same web process.
export function createReleaseReader(fetcher=fetch,clock=Date.now) {
  let value=null, expires=0, pending;
  return async()=>{
    if (clock()<expires) return value;
    if (!pending) pending=(async()=>{
      let found=null;
      try {
        const response=await fetcher(releaseUrl,{redirect:'error',signal:AbortSignal.timeout(1500)});
        if (!response.ok || !response.body) return;
        const parts=[];let length=0;
        for await (const chunk of response.body) {
          length+=chunk.length;
          if (length>256) return;
          parts.push(chunk);
        }
        const data=JSON.parse(Buffer.concat(parts).toString('utf8'));
        if (data && Object.keys(data).length===1 && isClassroomVersion(data.version)) found=data.version;
      } catch {}
      finally {
        value=found;
        expires=clock()+(found?300000:30000);
      }
    })().finally(()=>{pending=undefined;});
    await pending;
    return value;
  };
}

export function createClassroomVersionReader(checker, getLatestRelease=createReleaseReader()) {
  return async subject=>{
    const [student,latest]=await Promise.all([
      checker({subject,operation:'classroom-version'}).catch(()=>null),
      getLatestRelease(),
    ]);
    return {status:student?.status==='ok'?'ok':'unavailable',installed:student?.installed,latest};
  };
}
