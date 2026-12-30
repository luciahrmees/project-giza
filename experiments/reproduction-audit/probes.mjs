// Headline numbers that the published commands do not print.
// Each value is read from the experiment's own modules. No formula is repeated here.
// Usage, from the repository root: node experiments/reproduction-audit/probes.mjs NAME
import {readFileSync} from 'node:fs';
const read=p=>readFileSync(new URL('../../'+p,import.meta.url),'utf8');
const rows=p=>{const [head,...body]=read(p).trim().split('\n').map(l=>l.split(','));return body.map(r=>Object.fromEntries(head.map((k,i)=>[k,r[i]])))};
const probes={
 async hill(){
  const {records}=JSON.parse(read('twin/hill.json')),best=records.filter(r=>!r.flags.length);
  return {matches:best.length,height:best[0].height,width:best[0].width,ratio:best[0].ratio,share_pct:best[0].share*100};
 },
 async haul(){
  const {haul,ramp,rig}=await import('../../twin/analysis.js');const out={};
  const p={...rig,length:8,depth:1.5,density:2.7,mu:.2,effort:200,sledge:2};
  for(const grade of [5,10,15,20]){const a=haul({...p,grade},7);Object.assign(out,{[`run_${grade}`]:a.run,[`kN_${grade}`]:a.force/1000,[`crew_${grade}`]:a.crew,[`MJ_${grade}`]:a.work,[`fill_${grade}`]:ramp(grade).fill})}
  return {...out,t_1p5:haul({...p,grade:5},7).mass,t_2:haul({...p,depth:2,grade:5},7).mass};
 },
 async variants(){
  const {variant}=await import('../../twin/variants.js'),{defaults}=await import('../../twin/workshop.js');
  const b=variant('B',defaults),k=variant('K',defaults),j=variant('J',defaults);
  return {lane_m:b.stats.lane_m,turns:b.stats.turns,starts:b.lanes.length,min_riders:j.stats.minRiders,source_head:k.stats.required_m};
 },
 async charters(){
  const {variant}=await import('../../twin/variants.js'),{defaults}=await import('../../twin/workshop.js');
  const run=(k,crew,o={})=>{const w=variant(k,{...defaults,crew},o);for(let i=0;i<2200000&&!w.done;i++)w.step();return w};
  const f=run('F',48),e=variant('E',defaults),e2=variant('E',defaults,{returnMu:.2});
  return {D_strokes:run('D',52).stats.strokes,G_bites:run('G',55).stats.strokes,F_litres:f.water.s.applied+f.water.s.lost,F_trips:f.stats.jars,E_assist_low:e.stats.assist_N,E_assist_high:e2.stats.assist_N};
 },
 async gc(){
  const {trial,inputs}=await import('../../twin/gc/mechanics.js');const t=(id,o={})=>trial(id,{...inputs(id),...o});
  const flat=t('haul'),slope=t('ramp'),wide=t('ramp',{radius:20}),lift=t('lift'),beam=t('carrier'),core=t('core');
  const c=rows('experiments/gc/courses.csv');
  return {flat_kN:flat.demand_N/1000,flat_crew:flat.direct_crew,flat_N:flat.effort_N,slope_kN:slope.demand_N/1000,slope_crew:slope.direct_crew,slope_N:slope.effort_N,wide_walk:wide.walk_m,wide_N:wide.effort_N,torque:slope.torque_Nm,shear_MPa:slope.drum_shear_Pa/1e6,
   take_m:lift.take_m,lift_walk:lift.walk_m,lift_min:lift.seconds/60,lift_N:lift.peak_effort_N,moment:lift.beam_moment_Nm/1000,stress:lift.beam_stress_Pa/1e6,
   handle_kN:beam.peak_effort_N/1000,link_kN:beam.peak_link_N/1000,drop_m:beam.drop_m,out_kJ:beam.output_J/1000,in_kJ:beam.handle_work_J/1000,
   piles:core.piles,infill:core.infill,total:core.total,stacks:core.stacks,span:core.first_span_m,height:core.first_height_m,lane:core.lane_m,courses:c.length};
 },
 async capstan(){
  const {loads}=await import('../../twin/gc/capstan/loads.mjs');const a=loads(.6,1),b=loads(.15,1);
  return {force_kN:a.force/1000,high:a.moment/1000,low:b.moment/1000,cut_pct:100*(1-b.moment/a.moment),torque:a.ropeTorque/1000};
 },
 async crew(){
  const {Haul}=await import('../../twin/gc/crew/dynamics.js');const four=Haul.simulate({},4),six=Haul.simulate({},6);
  return {hours_4:four.hours,ph_4:four.personHours,hours_6:six.hours,ph_6:six.personHours,starts:four.starts,peak_kN:four.peak/1000,direct:Math.ceil(four.peak/200),two_stalls:+(Haul.simulate({},2).hours===null)};
 },
 async relay(){const {relay}=await import('../../expedition/routes.mjs');return {share_pct:100*relay({lifts:2}).minimumShare}},
 async up(){
  const {session}=await import('../../native/engine.mjs');const w=await session({team:'UP'});w.issue({op:'survey'});let f,start=null;
  // One-second blocks, so that the start of the haul can be read off the clock.
  for(let n=0;n<600000;n++){f=w.advance(1200);if(start===null&&f.build.mode==='haul')start=w.observe().time;if(f.done)break}
  const v=w.observe();w.close();return {sections:v.sections,trips:v.massTrips||v.loads,stock:v.used,before_h:start/3600,haul_min:(v.time-start)/60,total_h:v.time/3600,miss:v.delivery.miss};
 },
};
const name=process.argv[2];
if(!probes[name])throw Error('Choose one of '+Object.keys(probes).join(', '));
const log=console.log,table=console.table;console.log=console.table=()=>{};
const out=await probes[name]();console.log=log;console.table=table;
console.log(JSON.stringify(out,null,1));
