function isRecord(value:unknown):value is Record<string,unknown>{return !!value&&typeof value==="object"&&!Array.isArray(value);}
function canonicalize(value:unknown):unknown{
  if(Array.isArray(value)) return value.map(canonicalize);
  if(isRecord(value)) return Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonicalize(value[k])]));
  return value;
}
export function canonicalRuntimePayload(value:unknown):string{return JSON.stringify(canonicalize(value));}
function isHttpsRef(value:unknown):value is string{
  if(typeof value!=="string"||!value.trim())return false;
  try{const u=new URL(value);return u.protocol==="https:"&&!!u.hostname&&!u.username&&!u.password;}catch{return false;}
}
function decodeBase64Url(value:string):Uint8Array{
  if(!/^[A-Za-z0-9_-]+$/.test(value))throw new Error("invalid_base64url");
  const v=value.replace(/-/g,"+").replace(/_/g,"/"),p=v+"=".repeat((4-v.length%4)%4);
  const b=atob(p);return Uint8Array.from(b,c=>c.charCodeAt(0));
}
async function sha256Hex(value:string):Promise<string>{
  const d=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(value));
  return [...new Uint8Array(d)].map(b=>b.toString(16).padStart(2,"0")).join("");
}
export interface RuntimeAttestationExpectedContext{hostId:string;eventId:string;releaseId:string;artifactSha256:string;runtimeIdentity:string;}
export interface VerifiedRuntimeAttestation{
  attestationId:string;keyId:string;nonce:string;invocationId:string;deploymentRef:string;
  runtimeInvocationRef:string;issuedAt:string;payloadSha256:string;signature:string;payload:Record<string,unknown>;
}
export async function verifyRuntimeAttestation(
  envelope:unknown,publicJwk:JsonWebKey,expected:RuntimeAttestationExpectedContext,nowMs=Date.now(),
):Promise<VerifiedRuntimeAttestation|null>{
  try{
    if(!isRecord(envelope)||envelope.algorithm!=="Ed25519"||typeof envelope.key_id!=="string"||
      !envelope.key_id||typeof envelope.signature!=="string"||!isRecord(envelope.payload))return null;
    if(publicJwk.kty!=="OKP"||publicJwk.crv!=="Ed25519"||typeof publicJwk.x!=="string"||publicJwk.d!==undefined)return null;
    const p=envelope.payload,attestationId=String(p.attestation_id??""),nonce=String(p.nonce??"");
    const invocationId=String(p.invocation_id??""),issuedAt=String(p.issued_at??""),issuedMs=Date.parse(issuedAt);
    const deploymentRef=String(p.deployment_ref??""),runtimeInvocationRef=String(p.runtime_invocation_ref??"");
    if(p.schema!=="hso.host-runtime-attestation.v1"||p.host_id!==expected.hostId||p.event_id!==expected.eventId||
      p.release_id!==expected.releaseId||p.artifact_sha256!==expected.artifactSha256||
      p.deployment_identity!==expected.runtimeIdentity||!/^[A-Za-z0-9._:-]{8,128}$/.test(attestationId)||
      !/^[A-Za-z0-9_-]{32,128}$/.test(nonce)||!/^[A-Za-z0-9._:-]{8,128}$/.test(invocationId)||
      !Number.isFinite(issuedMs)||issuedMs<nowMs-300000||issuedMs>nowMs+60000||
      !isHttpsRef(deploymentRef)||!isHttpsRef(runtimeInvocationRef)||!Array.isArray(p.tests)||!p.tests.length||
      p.tests.some(t=>!isRecord(t)||t.status!=="PASS"||typeof t.scope!=="string"||!isHttpsRef(t.evidence_ref))||
      !p.tests.some(t=>isRecord(t)&&t.scope==="LIVE_HOST_RUNTIME"&&t.status==="PASS"&&t.evidence_ref===runtimeInvocationRef))return null;
    const canonical=canonicalRuntimePayload(p);
    const key=await crypto.subtle.importKey("jwk",publicJwk,{name:"Ed25519"},false,["verify"]);
    const sig=decodeBase64Url(envelope.signature);if(sig.byteLength!==64)return null;
    const sigBuffer=new ArrayBuffer(sig.byteLength);new Uint8Array(sigBuffer).set(sig);
    const data=new TextEncoder().encode(canonical),dataBuffer=new ArrayBuffer(data.byteLength);new Uint8Array(dataBuffer).set(data);
    if(!await crypto.subtle.verify({name:"Ed25519"},key,sigBuffer,dataBuffer))return null;
    return {attestationId,keyId:envelope.key_id,nonce,invocationId,deploymentRef,runtimeInvocationRef,
      issuedAt,payloadSha256:await sha256Hex(canonical),signature:envelope.signature,payload:p};
  }catch{return null;}
}
