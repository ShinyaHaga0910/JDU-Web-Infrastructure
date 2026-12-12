import test from 'node:test';
import assert from 'node:assert/strict';
import { createClassroomVersionReader, createReleaseReader } from './classroom-release.mjs';

test('teacher reads only the public release metadata and shares the five-minute cache',async()=>{
  let now=0,calls=0,current='v1.2.5';
  const getLatest=createReleaseReader(async(url,options)=>{
    assert.equal(url,'https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/classroom-release.json');
    assert.deepEqual(Object.keys(options).sort(),['redirect','signal']);
    assert.equal(options.redirect,'error');
    calls++;
    return Response.json({version:current});
  },()=>now);
  assert.deepEqual(await Promise.all([getLatest(),getLatest()]),['v1.2.5','v1.2.5']);
  current='v1.2.6';
  now=299999;
  assert.equal(await getLatest(),'v1.2.5');
  assert.equal(calls,1);
  now=300000;
  assert.equal(await getLatest(),'v1.2.6');
  assert.equal(calls,2);
});

test('installed and published versions stay independent during failures',async()=>{
  for(const response of [new Response(null,{status:503}),Response.json({version:'not-a-version'}),
    Response.json({version:'v1.2.5',extra:'a'.repeat(256)})]){
    const getVersion=createClassroomVersionReader(async event=>{
      assert.deepEqual(event,{subject:'123',operation:'classroom-version'});
      return {status:'ok',installed:'v1.2.4',latest:'v1.2.4'};
    },createReleaseReader(async()=>response));
    assert.deepEqual(await getVersion('123'),{status:'ok',installed:'v1.2.4',latest:null});
  }
  const unavailable=createClassroomVersionReader(async()=>{throw Error();},async()=> 'v1.2.5');
  assert.deepEqual(await unavailable('123'),{status:'unavailable',installed:undefined,latest:'v1.2.5'});
  const newer=createClassroomVersionReader(async()=>({status:'ok',installed:'v1.2.4',latest:'v1.2.4'}),async()=> 'v1.2.5');
  assert.deepEqual(await newer('123'),{status:'ok',installed:'v1.2.4',latest:'v1.2.5'});
});
