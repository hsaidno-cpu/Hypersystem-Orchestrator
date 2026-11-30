import {canonicalRuntimePayload,verifyRuntimeAttestation} from "./runtime-attestation.ts";
function b64url(bytes:Uint8Array){let s="";for(const b of bytes)s+=String.fromCharCode(b);return btoa(s).replace(/=/g,"").replace(/\+/g,"-").replace(/\//g,"_");}
Deno.test("Ed25519 runtime proof binds host release digest deployment identity and invocation",async()=>{
 const now=Date.now(),pair=await crypto.subtle.generateKey({name:"Ed25519"},true,["sign","verify"]) as CryptoKeyPair;
 const jwk=await crypto.subtle.exportKey("jwk",pair.publicKey);
 const payload={schema:"hso.host-runtime-attestation.v1",attestation_id:"attest-20261201-0001",
  nonce:"abcdefghijklmnopqrstuvwx0123456789ABCDEFG",host_id:"asfree-rpeds",event_id:"event-1",release_id:"release-1",
  artifact_sha256:"a".repeat(64),deployment_identity:"asfree-runtime-prod",
  deployment_ref:"https://runtime.example/deployments/1",runtime_invocation_ref:"https://runtime.example/invocations/1",
  invocation_id:"invocation-1",issued_at:new Date(now).toISOString(),
  tests:[{scope:"LIVE_HOST_RUNTIME",status:"PASS",evidence_ref:"https://runtime.example/invocations/1"}]};
 const canonical=canonicalRuntimePayload(payload),sig=new Uint8Array(await crypto.subtle.sign({name:"Ed25519"},pair.privateKey,new TextEncoder().encode(canonical)));
 const envelope={algorithm:"Ed25519",key_id:"asfree-key-v1",payload,signature:b64url(sig)};
 const expected={hostId:"asfree-rpeds",eventId:"event-1",releaseId:"release-1",artifactSha256:"a".repeat(64),runtimeIdentity:"asfree-runtime-prod"};
 const valid=await verifyRuntimeAttestation(envelope,jwk,expected,now);
 if(!valid||valid.payloadSha256.length!==64)throw new Error("valid runtime proof rejected");
 if(await verifyRuntimeAttestation(envelope,jwk,{...expected,hostId:"hsar"},now))throw new Error("cross-host proof accepted");
 if(await verifyRuntimeAttestation(envelope,jwk,{...expected,artifactSha256:"b".repeat(64)},now))throw new Error("wrong artifact accepted");
 const changed={...envelope,payload:{...payload,deployment_ref:"https://runtime.example/deployments/other"}};
 if(await verifyRuntimeAttestation(changed,jwk,expected,now))throw new Error("tampered payload accepted");
 const stalePayload={...payload,issued_at:new Date(now-600000).toISOString()};
 const staleSig=new Uint8Array(await crypto.subtle.sign({name:"Ed25519"},pair.privateKey,new TextEncoder().encode(canonicalRuntimePayload(stalePayload))));
 if(await verifyRuntimeAttestation({...envelope,payload:stalePayload,signature:b64url(staleSig)},jwk,expected,now))throw new Error("stale proof accepted");
});
