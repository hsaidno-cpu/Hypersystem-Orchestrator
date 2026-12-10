"use strict";
const crypto = require("node:crypto");
const manifest = require("./skills.json");
const BASELINE = process.env.HSO_BASELINE_SHA;
const AUDIENCE = process.env.HSO_AUDIENCE || "urn:hso:hyper-orchestrator:mcp:v1";
const ISSUER = process.env.HSO_ISSUER || "urn:hso:hyper-orchestrator-host:v1";
const PROTOCOL = "2025-03-26";
const HOST_ID = "hso-hyper-orchestrator-host";
const b64u = v => Buffer.from(v).toString("base64url");
const sha256 = v => crypto.createHash("sha256").update(v).digest("hex");
function safeEqual(a,b){if(typeof a!=="string"||typeof b!=="string")return false;const x=Buffer.from(a),y=Buffer.from(b);return x.length===y.length&&crypto.timingSafeEqual(x,y);}
function decode(s){return JSON.parse(Buffer.from(s,"base64url").toString("utf8"));}
function signJws(payload,pem,kid){const h=b64u(JSON.stringify({alg:"RS256",typ:"JWT",kid}));const p=b64u(JSON.stringify(payload));const input=h+"."+p;const sig=crypto.sign("RSA-SHA256",Buffer.from(input),crypto.createPrivateKey(pem));return {jws:input+"."+sig.toString("base64url"),payload};}
function verifyJwt(token){
 if(typeof token!=="string")throw new Error("missing_bearer_token");const p=token.split(".");if(p.length!==3)throw new Error("malformed_bearer_token");
 const h=decode(p[0]),c=decode(p[1]);if(h.alg!=="RS256"||h.kid!==process.env.HSO_JWT_KID)throw new Error("unexpected_token_signing_key");
 const ok=crypto.verify("RSA-SHA256",Buffer.from(p[0]+"."+p[1]),crypto.createPublicKey(process.env.HSO_JWT_PUBLIC_KEY),Buffer.from(p[2],"base64url"));
 const now=Math.floor(Date.now()/1000);if(!ok||c.iss!==ISSUER||c.aud!==AUDIENCE||c.exp<=now||c.nbf>now)throw new Error("invalid_or_expired_bearer_token");return c;
}
function bearer(req){const m=/^Bearer\s+(.+)$/i.exec(String(req.headers.authorization||""));if(!m)throw new Error("bearer_token_required");return verifyJwt(m[1]);}
function makeReceipt(f){
 const payload={schema_version:"hso.host-receipt.v1",receipt_id:crypto.randomUUID(),issuer:ISSUER,host_id:HOST_ID,host_version:"0.1.0",issued_at:new Date().toISOString(),status:f.status,operation:f.operation,reviewer_principal:f.principal,session_id:f.session_id,target_sha:BASELINE,plugin_id:manifest.plugin_id,release_id:manifest.release_id,plugin_version:manifest.version,package_sha256:manifest.package_sha256,skill_id:f.skill_id||null,skill_sha256:f.skill_sha256||null,request_id:f.request_id,request_digest_sha256:f.request_digest_sha256,output_sha256:f.output_sha256||null,execution_mode:f.execution_mode||null,authority_scope:"HSAR_DELEGATED_P0_READ_ONLY",result:f.result};
 return signJws(payload,process.env.HSO_RECEIPT_PRIVATE_KEY,process.env.HSO_RECEIPT_KID);
}
function json(res,status,value){res.statusCode=status;res.setHeader("content-type","application/json; charset=utf-8");res.setHeader("cache-control","no-store");res.end(JSON.stringify(value));}
function parseBody(req){if(req.body&&typeof req.body==="object")return req.body;if(typeof req.body==="string")return JSON.parse(req.body||"{}");return {};}
function publicJwk(pem,kid){const key=crypto.createPublicKey(pem).export({format:"jwk"});return {...key,kid,alg:"RS256",use:"sig"};}
function skillIndex(){return manifest.skills.map(s=>({skill_id:s.skill_id,source_path:s.source_path,skill_sha256:sha256(s.content),bytes:Buffer.byteLength(s.content,"utf8")}));}
function toolList(){return [
 {name:"hyper_host_index_status",description:"Return exact host index status, six Hyper-Orchestrator skill digests, and a signed host receipt.",inputSchema:{type:"object",properties:{target_sha:{type:"string"}},additionalProperties:false}},
 {name:"invoke_hyper_skill",description:"Authenticated host-native dispatch of one immutable Hyper-Orchestrator skill instruction package. Returns the exact skill instructions and a signed receipt bound to package/version/digest and target SHA. The caller performs model reasoning over the returned context.",inputSchema:{type:"object",required:["skill_id","task","target_sha"],properties:{skill_id:{type:"string",enum:manifest.skills.map(s=>s.skill_id)},task:{type:"string",minLength:30,maxLength:12000},target_sha:{type:"string"}},additionalProperties:false}}
];}
async function oauth(req,res){
 const b=parseBody(req);let id=b.client_id,secret=b.client_secret;const a=/^Basic\s+(.+)$/i.exec(String(req.headers.authorization||""));
 if(a){const raw=Buffer.from(a[1],"base64").toString("utf8");const i=raw.indexOf(":");if(i>=0){id=raw.slice(0,i);secret=raw.slice(i+1);}}
 if(!safeEqual(id,process.env.HSO_MCP_CLIENT_ID)||!safeEqual(secret,process.env.HSO_MCP_CLIENT_SECRET))return json(res,401,{error:"invalid_client"});
 if((b.grant_type||"client_credentials")!=="client_credentials")return json(res,400,{error:"unsupported_grant_type"});
 const scopes=String(b.scope||"hyper:index hyper:invoke").trim().split(/\s+/).filter(Boolean),allowed=new Set(["hyper:index","hyper:invoke"]);
 if(!scopes.length||scopes.some(s=>!allowed.has(s)))return json(res,400,{error:"invalid_scope"});
 const now=Math.floor(Date.now()/1000),claims={iss:ISSUER,sub:id,aud:AUDIENCE,iat:now,nbf:now-1,exp:now+300,jti:crypto.randomUUID(),scope:scopes.join(" "),principal:"hso-runtime-client"};
 const token=signJws(claims,process.env.HSO_JWT_PRIVATE_KEY,process.env.HSO_JWT_KID).jws;
 return json(res,200,{access_token:token,token_type:"Bearer",expires_in:300,scope:scopes.join(" ")});
}
async function handleMcp(req,res){
 const claims=bearer(req),b=parseBody(req),method=b.method;
 if(method==="notifications/initialized"){res.statusCode=202;return res.end();}
 if(method==="initialize"){const sid=crypto.randomUUID();res.setHeader("Mcp-Session-Id",sid);return json(res,200,{jsonrpc:"2.0",id:b.id,result:{protocolVersion:PROTOCOL,capabilities:{tools:{listChanged:false}},serverInfo:{name:HOST_ID,version:"0.1.0"}}});}
 if(method==="tools/list")return json(res,200,{jsonrpc:"2.0",id:b.id,result:{tools:toolList()}});
 if(method!=="tools/call")return json(res,400,{jsonrpc:"2.0",id:b.id,error:{code:-32601,message:"method_not_found"}});
 const name=b.params?.name,args=b.params?.arguments||{},requestId=String(b.id||crypto.randomUUID()),sessionId=String(req.headers["mcp-session-id"]||"stateless");
 if(name==="hyper_host_index_status"){
  if(!String(claims.scope).split(" ").includes("hyper:index"))return json(res,403,{error:"insufficient_scope"});
  if(args.target_sha&&args.target_sha!==BASELINE)return json(res,409,{error:"baseline_sha_mismatch"});
  const skills=skillIndex(),digest=sha256(JSON.stringify(skills));
  const receipt=makeReceipt({operation:"INDEX_STATUS",status:"INDEXED",principal:claims.sub,session_id:sessionId,request_id:requestId,request_digest_sha256:sha256(JSON.stringify(args)),output_sha256:digest,result:"Six exact release skill documents indexed and SHA-256 measured at runtime."});
  const data={status:"INDEXED",host_id:HOST_ID,baseline_sha:BASELINE,plugin_id:manifest.plugin_id,release_id:manifest.release_id,version:manifest.version,package_sha256:manifest.package_sha256,skill_count:skills.length,skills,receipt};
  return json(res,200,{jsonrpc:"2.0",id:b.id,result:{content:[{type:"text",text:JSON.stringify(data)}],structuredContent:data,isError:false}});
 }
 if(name==="invoke_hyper_skill"){
  if(!String(claims.scope).split(" ").includes("hyper:invoke"))return json(res,403,{error:"insufficient_scope"});
  if(args.target_sha!==BASELINE)return json(res,409,{error:"baseline_sha_mismatch",expected:BASELINE});
  const skill=manifest.skills.find(s=>s.skill_id===args.skill_id);if(!skill)return json(res,404,{error:"skill_not_found"});
  if(typeof args.task!=="string"||args.task.length<30||args.task.length>12000)return json(res,400,{error:"task_out_of_bounds"});
  const skillHash=sha256(skill.content),taskDigest=sha256(JSON.stringify({skill_id:skill.skill_id,task:args.task,target_sha:args.target_sha}));
  const receipt=makeReceipt({operation:"INVOKE",status:"DISPATCHED",principal:claims.sub,session_id:sessionId,request_id:requestId,request_digest_sha256:taskDigest,skill_id:skill.skill_id,skill_sha256:skillHash,output_sha256:sha256(skill.content),execution_mode:"HOST_NATIVE_SKILL_CONTEXT_DISPATCH",result:"Exact skill instructions and scoped task were dispatched to the authenticated caller. Semantic/model execution occurs in the caller runtime."});
  const data={status:"DISPATCHED",host_id:HOST_ID,host_principal:claims.sub,session_id:sessionId,baseline_sha:BASELINE,plugin_id:manifest.plugin_id,release_id:manifest.release_id,version:manifest.version,package_sha256:manifest.package_sha256,skill_id:skill.skill_id,skill_sha256:skillHash,task_digest_sha256:taskDigest,execution_mode:"HOST_NATIVE_SKILL_CONTEXT_DISPATCH",semantic_execution:"CALLER_RUNTIME_REQUIRED",skill_context:skill.content,receipt};
  return json(res,200,{jsonrpc:"2.0",id:b.id,result:{content:[{type:"text",text:JSON.stringify(data)}],structuredContent:data,isError:false}});
 }
 return json(res,404,{jsonrpc:"2.0",id:b.id,error:{code:-32601,message:"tool_not_found"}});
}
module.exports=async function handler(req,res){
 try{
  const p=new URL(req.url,"http://local").pathname.replace(/^\/api/,"")||"/";
  if(p==="/healthz"&&req.method==="GET")return json(res,200,{status:"READY",host_id:HOST_ID,baseline_sha:BASELINE,plugin_id:manifest.plugin_id,release_id:manifest.release_id,version:manifest.version,package_sha256:manifest.package_sha256,skill_count:manifest.skills.length,capability:"authenticated_remote_mcp_skill_context_dispatch"});
  if((p==="/.well-known/jwks.json"||p==="/jwks")&&req.method==="GET")return json(res,200,{keys:[publicJwk(process.env.HSO_JWT_PUBLIC_KEY,process.env.HSO_JWT_KID),publicJwk(process.env.HSO_RECEIPT_PUBLIC_KEY,process.env.HSO_RECEIPT_KID)]});
  if(p==="/oauth/token"&&req.method==="POST")return await oauth(req,res);
  if(p==="/mcp"&&req.method==="POST")return await handleMcp(req,res);
  return json(res,404,{error:"not_found"});
 }catch(err){const m=String(err?.message||"internal_error");const s=m.includes("token")||m.includes("bearer")?401:400;return json(res,s,{error:m});}
};
