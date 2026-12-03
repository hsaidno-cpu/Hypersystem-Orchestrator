"use strict";
const crypto=require("node:crypto");
const policy=require("./evaluator.json");
const BASELINE=process.env.EXPECTED_BASELINE_SHA;
const ISSUER=process.env.EVAL_ISSUER||"urn:hso:evaluator-team-runner:v1";
const AUDIENCE=process.env.EVAL_AUDIENCE||"urn:hso:independent-acceptance:v1";
const b64u=v=>Buffer.from(v).toString("base64url");
function safeEqual(a,b){if(typeof a!=="string"||typeof b!=="string")return false;const x=Buffer.from(a),y=Buffer.from(b);return x.length===y.length&&crypto.timingSafeEqual(x,y);}
function decode(s){return JSON.parse(Buffer.from(s,"base64url").toString("utf8"));}
function signJws(payload,pem,kid){const h=b64u(JSON.stringify({alg:"RS256",typ:"JWT",kid})),p=b64u(JSON.stringify(payload)),input=h+"."+p,sig=crypto.sign("RSA-SHA256",Buffer.from(input),crypto.createPrivateKey(pem));return {jws:input+"."+sig.toString("base64url"),payload};}
function verifyToken(req){const m=/^Bearer\s+(.+)$/i.exec(String(req.headers.authorization||""));if(!m)throw new Error("bearer_token_required");const p=m[1].split(".");if(p.length!==3)throw new Error("malformed_token");const h=decode(p[0]),c=decode(p[1]);if(h.alg!=="RS256"||h.kid!==process.env.EVAL_JWT_KID)throw new Error("wrong_signing_key");const ok=crypto.verify("RSA-SHA256",Buffer.from(p[0]+"."+p[1]),crypto.createPublicKey(process.env.EVAL_JWT_PUBLIC_KEY),Buffer.from(p[2],"base64url"));const now=Math.floor(Date.now()/1000);if(!ok||c.iss!==ISSUER||c.aud!==AUDIENCE||c.exp<=now||!String(c.scope).split(" ").includes("evaluator:accept"))throw new Error("invalid_or_expired_token");return c;}
function parseBody(req){if(req.body&&typeof req.body==="object")return req.body;if(typeof req.body==="string")return JSON.parse(req.body||"{}");return {};}
function json(res,status,v){res.statusCode=status;res.setHeader("content-type","application/json; charset=utf-8");res.setHeader("cache-control","no-store");res.end(JSON.stringify(v));}
function verifyHostReceipt(record){
 if(!record||typeof record.jws!=="string")return {ok:false,reason:"missing_jws"};
 const p=record.jws.split(".");if(p.length!==3)return {ok:false,reason:"malformed_jws"};const h=decode(p[0]),payload=decode(p[1]);
 if(h.alg!=="RS256"||h.kid!==process.env.HOST_RECEIPT_KID)return {ok:false,reason:"unexpected_host_receipt_key"};
 const ok=crypto.verify("RSA-SHA256",Buffer.from(p[0]+"."+p[1]),crypto.createPublicKey(process.env.HOST_RECEIPT_PUBLIC_KEY),Buffer.from(p[2],"base64url"));
 if(!ok)return {ok:false,reason:"invalid_host_receipt_signature"};
 const expected={target_sha:BASELINE,plugin_id:process.env.EXPECTED_PLUGIN_ID,release_id:process.env.EXPECTED_RELEASE_ID,plugin_version:process.env.EXPECTED_PLUGIN_VERSION,package_sha256:process.env.EXPECTED_PACKAGE_SHA256,host_id:"hso-hyper-orchestrator-host",status:"DISPATCHED",operation:"INVOKE",execution_mode:"HOST_NATIVE_SKILL_CONTEXT_DISPATCH"};
 for(const [k,v] of Object.entries(expected))if(payload[k]!==v)return {ok:false,reason:"receipt_field_mismatch:"+k,payload};
 return {ok:true,payload};
}
async function oauth(req,res){
 const b=parseBody(req);let id=b.client_id,secret=b.client_secret;const a=/^Basic\s+(.+)$/i.exec(String(req.headers.authorization||""));if(a){const raw=Buffer.from(a[1],"base64").toString("utf8"),i=raw.indexOf(":");if(i>=0){id=raw.slice(0,i);secret=raw.slice(i+1);}}
 if(!safeEqual(id,process.env.EVAL_CLIENT_ID)||!safeEqual(secret,process.env.EVAL_CLIENT_SECRET))return json(res,401,{error:"invalid_client"});
 if((b.grant_type||"client_credentials")!=="client_credentials")return json(res,400,{error:"unsupported_grant_type"});
 const now=Math.floor(Date.now()/1000),claims={iss:ISSUER,sub:id,aud:AUDIENCE,iat:now,nbf:now-1,exp:now+300,jti:crypto.randomUUID(),scope:"evaluator:accept",principal:"evaluator-team-runner"};
 return json(res,200,{access_token:signJws(claims,process.env.EVAL_JWT_PRIVATE_KEY,process.env.EVAL_JWT_KID).jws,token_type:"Bearer",expires_in:300,scope:claims.scope});
}
async function evaluate(req,res){
 const caller=verifyToken(req),b=parseBody(req),forbidden=["implementer_assessment","expected_disposition","prior_findings","implementer_conclusion"];
 if(forbidden.some(k=>Object.prototype.hasOwnProperty.call(b,k)))return json(res,400,{error:"blind_first_pass_input_contaminated"});
 if(b.target_sha!==BASELINE)return json(res,409,{error:"target_sha_mismatch",expected:BASELINE});
 const plugin=b.package_identity||{},identityOk=plugin.plugin_id===process.env.EXPECTED_PLUGIN_ID&&plugin.release_id===process.env.EXPECTED_RELEASE_ID&&plugin.version===process.env.EXPECTED_PLUGIN_VERSION&&plugin.package_sha256===process.env.EXPECTED_PACKAGE_SHA256;
 const expected=["hyper-orchestrator","recursive-atomic-decomposition","adversarial-root-cause-intelligence","evidence-9e-assurance","hsar-specialist-routing","trilogy-comparative-synthesis"];
 const raw=Array.isArray(b.host_receipts)?b.host_receipts:[],checked=raw.map(verifyHostReceipt),valid=checked.filter(x=>x.ok).map(x=>x.payload),ids=valid.map(x=>x.skill_id);
 const six=expected.every(s=>ids.includes(s))&&new Set(ids).size===6&&valid.length===6;
 const separate=valid.every(x=>x.reviewer_principal!==caller.sub&&x.reviewer_principal==="hso-hyper-orchestrator-runtime");
 const hostPass=identityOk&&six&&separate&&checked.length===6&&checked.every(x=>x.ok);
 const tests=[
  {test_id:"EV-HOST-001",name:"package release and archive digest binding",status:identityOk?"PASS":"FAIL"},
  {test_id:"EV-HOST-002",name:"six unique signed host invocation receipts",status:six?"PASS":"FAIL"},
  {test_id:"EV-HOST-003",name:"receipt signatures and baseline binding",status:checked.length===6&&checked.every(x=>x.ok)?"PASS":"FAIL"},
  {test_id:"EV-HOST-004",name:"implementer/evaluator principal separation",status:separate?"PASS":"FAIL"},
  {test_id:"EV-HOST-005",name:"semantic skill execution beyond instruction dispatch",status:"NOT_RUN"},
  {test_id:"EV-HOST-006",name:"Notion Custom Agent session with distinct agent identity",status:"BLOCKED"}
 ];
 const report={
  schema_version:"hso.evaluator-report.v1",case_id:String(b.case_id||"HSO-HYPER-P0-INDEPENDENT-ACCEPTANCE"),
  reviewer_id:"evaluator-team-runner/1.0.0",reviewer_principal:caller.sub,reviewer_issuer:ISSUER,
  session_id:crypto.randomUUID(),review_mode:"DETERMINISTIC_BLIND_FIRST_PASS",blind_first_pass:true,
  implementer_conclusion_supplied:false,target_sha:BASELINE,package_identity:plugin,
  host_activation:hostPass?"PASS":"FAIL",valid_host_receipt_count:valid.length,skill_ids:ids.sort(),
  tests,
  findings:hostPass?[
   {finding_id:"F-EVAL-001",severity:"P1",status:"OPEN",title:"Semantic skill execution not evidenced",detail:"The six receipts prove authenticated dispatch of the exact skill instruction contexts. Each receipt explicitly states that semantic/model execution occurs in the caller runtime. No completed skill-result receipt is present."},
   {finding_id:"F-EVAL-002",severity:"P1",status:"OPEN",title:"Notion Custom Agent session unavailable",detail:"No authenticated Notion Custom Agent identity/session or agent-native invocation receipt was supplied."}
  ]:[{finding_id:"F-EVAL-000",severity:"P0",status:"OPEN",title:"Evidence integrity/receipt validation failed",detail:"Package identity, signature, baseline, reviewer separation or six-skill receipt checks failed."}],
  overall_disposition:hostPass?"HOLD":"FAIL",closure_authorized:false,human_disposition_required:true,evaluated_at:new Date().toISOString()
 };
 return json(res,200,{status:"SIGNED_REPORT_ISSUED",report,signed_report:signJws(report,process.env.EVAL_REPORT_PRIVATE_KEY,process.env.EVAL_REPORT_KID)});
}
module.exports=async function handler(req,res){
 try{
  const p=new URL(req.url,"http://local").pathname.replace(/^\/api/,"")||"/";
  if(p==="/healthz"&&req.method==="GET")return json(res,200,{status:"READY",service:"evaluator-team-runner",version:"1.0.0",independent_principal:"evaluator-team-runner",signing_kid:process.env.EVAL_REPORT_KID,expected_target_sha:BASELINE,mode:"deterministic_blind_evidence_audit"});
  if((p==="/.well-known/jwks.json"||p==="/jwks")&&req.method==="GET"){const a=crypto.createPublicKey(process.env.EVAL_JWT_PUBLIC_KEY).export({format:"jwk"}),b=crypto.createPublicKey(process.env.EVAL_REPORT_PUBLIC_KEY).export({format:"jwk"});return json(res,200,{keys:[{...a,kid:process.env.EVAL_JWT_KID,alg:"RS256",use:"sig"},{...b,kid:process.env.EVAL_REPORT_KID,alg:"RS256",use:"sig"}]});}
  if(p==="/oauth/token"&&req.method==="POST")return await oauth(req,res);
  if(p==="/evaluate"&&req.method==="POST"){verifyToken(req);return await evaluate(req,res);}
  return json(res,404,{error:"not_found"});
 }catch(err){return json(res,401,{error:String(err?.message||"unauthorized")});}
};
