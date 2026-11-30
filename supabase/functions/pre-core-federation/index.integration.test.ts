import {createFederationHandler} from "./index.ts";
type Row=Record<string,any>;type State={tables:Record<string,Row[]>;artifact:Uint8Array;vaultReads?:number};
class FakeQuery{
 private filters:Array<[string,unknown]>=[];private mode:"select"|"insert"|"update"="select";private payload:any;
 constructor(private state:State,private table:string){}
 select(_s="*"){return this;}eq(k:string,v:unknown){this.filters.push([k,v]);return this;}
 order(_k:string,_o?:unknown){return this;}limit(_n:number){return this;}or(_v:string){return this;}
 insert(v:any){this.mode="insert";this.payload=v;return this;}update(v:any){this.mode="update";this.payload=v;return this;}
 maybeSingle(){return this.execute().then(r=>({...r,data:r.data?.[0]??null}));}
 single(){return this.execute().then(r=>({...r,data:r.data?.[0]??null}));}
 then(ok:any,bad?:any){return this.execute().then(ok,bad);}
 private async execute():Promise<{data:any;error:any}>{
  const rows=this.state.tables[this.table]??(this.state.tables[this.table]=[]);
  const matches=()=>rows.filter(r=>this.filters.every(([k,v])=>r[k]===v));
  if(this.mode==="select")return{data:matches().map(r=>({...r})),error:null};
  if(this.mode==="insert"){const vals=Array.isArray(this.payload)?this.payload:[this.payload];
   const added=vals.map((v:Row)=>{const row={...v,id:v.id??`test-${rows.length+1}`};rows.push(row);return{...row};});
   return{data:added,error:null};}
  const updated=matches().map(r=>{Object.assign(r,this.payload);return{...r};});return{data:updated,error:null};
 }
}
function clientFactory(state:State){return(_u:string,_k:string,_o:unknown)=>({
 from:(t:string)=>new FakeQuery(state,t),rpc:async()=>{state.vaultReads=(state.vaultReads??0)+1;return {data:null,error:{message:"not found"}};},
 storage:{from:(_b:string)=>({download:async()=>{
   const artifactBuffer=new ArrayBuffer(state.artifact.byteLength);
   new Uint8Array(artifactBuffer).set(state.artifact);
   return {data:new Blob([artifactBuffer]),error:null};
  },upload:async()=>({data:{},error:null})})},
});}
function toHex(b:Uint8Array){return[...b].map(x=>x.toString(16).padStart(2,"0")).join("");}
async function hmac(secret:string,raw:string){
 const key=await crypto.subtle.importKey("raw",new TextEncoder().encode(secret),{name:"HMAC",hash:"SHA-256"},false,["sign"]);
 return"sha256="+toHex(new Uint8Array(await crypto.subtle.sign("HMAC",key,new TextEncoder().encode(raw))));
}
function b64url(b:Uint8Array){let s="";for(const x of b)s+=String.fromCharCode(x);return btoa(s).replace(/=/g,"").replace(/\+/g,"-").replace(/\//g,"_");}
function b64json(v:unknown){return b64url(new TextEncoder().encode(JSON.stringify(v)));}
async function verifierToken(aud:string){
 const pair=await crypto.subtle.generateKey({name:"RSASSA-PKCS1-v1_5",modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:"SHA-256"},true,["sign","verify"]) as CryptoKeyPair;
 const jwk={...(await crypto.subtle.exportKey("jwk",pair.publicKey)),kid:"fixture-key"},now=Math.floor(Date.now()/1000);
 const claims={iss:"https://token.actions.githubusercontent.com",aud:aud,exp:now+600,nbf:now-30,
 repository:"hsaidno-cpu/pre-rpeds-shared-roadmap-dna",repository_id:"1474410668",repository_owner_id:"252522977",
 ref:"refs/heads/main",workflow_ref:"hsaidno-cpu/pre-rpeds-shared-roadmap-dna/.github/workflows/pre-release-verify.yml@refs/heads/main"};
 const input=b64json({alg:"RS256",kid:"fixture-key"})+"."+b64json(claims);
 const sig=await crypto.subtle.sign("RSASSA-PKCS1-v1_5",pair.privateKey,new TextEncoder().encode(input));
 return{token:input+"."+b64url(new Uint8Array(sig)),jwk};
}
Deno.test("Deno.serve HTTP routes: artifact/latest/adoption/reconcile and OIDC-only attest",async()=>{
 const artifact=new TextEncoder().encode("fixture-artifact");
 const digest=toHex(new Uint8Array(await crypto.subtle.digest("SHA-256",artifact)));
 const hostSecret="fixture-host-secret",syncSecret="fixture-sync-secret",verifierSecret="fixture-verifier-secret";
 const release={event_id:"event-test-01",release_id:"release-test-01",release_version:"1.0.0",
 artifact_sha256:digest,processing_state:"RELEASED",artifact_digest_verified:true,issuer_signature_verified:true,
 contract_validated:true,release_channel:"stable",capability_classes:["SHARED_DNA"],
 payload:{target_host_ids:["hsar"],is_breaking:true,release_channel:"stable"}};
 const host={host_id:"hsar",enabled:true,host_auth_status:"CONFIGURED",host_auth_secret_ref:"HSAR_TEST_TOKEN",
 subscribed_channel:"all",repository_url:"https://github.com/hsaidno-cpu/HSAR",policy_profile_status:"VERIFIED",
 auto_adopt_nonbreaking:false,adapter_version:"0.1.0"};
 const state:State={artifact,tables:{pre_host_subscriptions:[{...host}],pre_kernel_releases:[{...release}],
 pre_host_adoption_receipts:[{id:"receipt-1",event_id:release.event_id,host_id:"hsar",adoption_state:"HELD"}],
 pre_host_ci_workflow_policies:[],pre_host_runtime_signing_keys:[],pre_host_runtime_attestations:[]}};
 const keys=["SUPABASE_URL","SUPABASE_SERVICE_ROLE_KEY","HSO_SYNC_TOKEN","HSAR_TEST_TOKEN","PRE_RELEASE_VERIFIER_TOKEN"];
 const prior=Object.fromEntries(keys.map(k=>[k,Deno.env.get(k)]));
 Deno.env.set("SUPABASE_URL","https://supabase.integration.test");Deno.env.set("SUPABASE_SERVICE_ROLE_KEY","test-service-role");
 Deno.env.set("HSO_SYNC_TOKEN",syncSecret);Deno.env.set("HSAR_TEST_TOKEN",hostSecret);Deno.env.set("PRE_RELEASE_VERIFIER_TOKEN",verifierSecret);
 const server=Deno.serve({hostname:"127.0.0.1",port:0},createFederationHandler(clientFactory(state)));
 const base=`http://127.0.0.1:${server.addr.port}/functions/v1/pre-core-federation`,realFetch=globalThis.fetch;
 try{
  const latest=await fetch(base+"/latest?host_id=hsar",{headers:{authorization:"Bearer "+hostSecret}});
  const latestBody=await latest.json();if(latest.status!==200||latestBody.latest_release?.event_id!==release.event_id)throw new Error("GET /latest target release failed");
  state.tables.pre_kernel_releases[0].payload.target_host_ids=["asfree-rpeds"];
  const denied=await fetch(`${base}/artifact?sha256=${digest}&host_id=hsar`,{headers:{"x-host-token":hostSecret}});
  if(denied.status!==403)throw new Error("GET /artifact non-target isolation failed");
  state.tables.pre_kernel_releases[0].payload.target_host_ids=["hsar"];
  const allowed=await fetch(`${base}/artifact?sha256=${digest}&host_id=hsar`,{headers:{"x-host-token":hostSecret}});
  if(allowed.status!==200||(await allowed.arrayBuffer()).byteLength!==artifact.byteLength)throw new Error("GET /artifact target access failed");
  const body=JSON.stringify({event_id:release.event_id,host_id:"hsar",adoption_state:"HELD",reason:"integration"});
  const adopted=await fetch(base+"/adoption",{method:"POST",headers:{"content-type":"application/json","x-hso-signature":await hmac(hostSecret,body)},body});
  const adoptedBody=await adopted.json();if(adopted.status!==200||adoptedBody.adoption_state!=="HELD")throw new Error("POST /adoption failed");
  const verifiedBody=JSON.stringify({event_id:release.event_id,host_id:"hsar",adoption_state:"VERIFIED",
    adapter_disposition:"DIRECT_COMPATIBLE",adapter_version:"0.1.0",policy_refs:["https://policy.example/policy/1"],
    rollback_ref:"https://github.com/hsaidno-cpu/HSAR/commit/abcdef1234567890",readback_version:"1.0.0",
    readback_digest:digest,artifact_sha256:digest,runtime_attestation:{algorithm:"Ed25519",key_id:"not-enrolled",
      payload:{schema:"hso.host-runtime-attestation.v1"},signature:"invalid"}});
  const verifiedResponse=await fetch(base+"/adoption",{method:"POST",
    headers:{"content-type":"application/json","x-hso-signature":await hmac(hostSecret,verifiedBody)},body:verifiedBody});
  const verifiedBodyResult=await verifiedResponse.json();
  if(verifiedResponse.status!==409||verifiedBodyResult.error!=="signed_host_runtime_attestation_invalid_or_untrusted")
    throw new Error("unregistered runtime key was allowed to produce VERIFIED");
  const recBody=JSON.stringify({trigger_kind:"integration-test"});
  const reconciled=await fetch(base+"/reconcile",{method:"POST",headers:{"content-type":"application/json","x-hso-signature":await hmac(syncSecret,recBody)},body:recBody});
  if(reconciled.status!==200)throw new Error("POST /reconcile failed");
  const oidc=await verifierToken("https://supabase.integration.test/functions/v1/pre-core-federation");
  Deno.env.delete("HSO_SYNC_TOKEN");Deno.env.delete("PRE_RELEASE_VERIFIER_TOKEN");
  const vaultReadsBeforeOidc=state.vaultReads??0;
  globalThis.fetch=async(input:RequestInfo|URL,init?:RequestInit)=>{
   if(String(input)==="https://token.actions.githubusercontent.com/.well-known/jwks")
    return new Response(JSON.stringify({keys:[oidc.jwk]}),{status:200,headers:{"content-type":"application/json"}});
   return realFetch(input,init);
  };
  const attested=await fetch(base+"/attest",{method:"POST",headers:{authorization:"Bearer "+oidc.token,"content-type":"application/json"},body:"{}"});
  const aBody=await attested.json();if(attested.status!==422||aBody.error!=="complete_release_attestation_required")
   throw new Error("OIDC-only POST /attest authentication path failed");
  if((state.vaultReads??0)!==vaultReadsBeforeOidc)
   throw new Error("OIDC-only POST /attest made unnecessary Vault RPC calls");
 }finally{
  globalThis.fetch=realFetch;await server.shutdown();
  for(const k of keys){const v=prior[k];if(v===undefined)Deno.env.delete(k);else Deno.env.set(k,v);}
 }
});
