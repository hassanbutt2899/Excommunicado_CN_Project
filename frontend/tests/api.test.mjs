import {test} from 'node:test';import assert from 'node:assert/strict';import {api} from '../src/api.js';
test('unwraps actual API envelope',async()=>{global.fetch=async(url,opts)=>{assert.equal(url,'/api/v1/crypto/');assert.equal(opts.credentials,'same-origin');return new Response(JSON.stringify({success:true,data:[{symbol:'BTC'}]}))};assert.deepEqual(await api('/crypto/'),[{symbol:'BTC'}])});
test('reports proxy HTML errors',async()=>{global.fetch=async()=>new Response('<html>bad gateway</html>',{status:502});await assert.rejects(api('/health'),/non-JSON/)});
test('preserves unauthorized status',async()=>{global.fetch=async()=>new Response(JSON.stringify({success:false,error:'Login required'}),{status:401});await assert.rejects(api('/auth/me'),{status:401,message:'Login required'})});
test('handles connection failure',async()=>{global.fetch=async()=>{throw new TypeError('fetch failed')};await assert.rejects(api('/health'),/Cannot reach API/)});
