const fs=require('fs');const {Scenario,textOf}=require('./c.js');
const CITY='양평 북평 계 남피 업 진양 평원 북해 하비 소패 복양 진류 허창 여남 낙양 장안 천수 무위 수춘 여강 건업 오 회계 시상 완 신야 양양 상용 강릉 강하 장사 무릉 계양 영릉 영안 한중 자동 강주 성도 운남'.split(' ');
const D='../../',P={26:'San12PK_와룡_창천이사_v1.0.1/scenarios/26_창천이사/Scenario26.dat',27:'San12PK_와룡_동오멸망전_v1.0.1/scenarios/27_동오멸망전/Scenario27.dat'};
for(const n in P){const s=new Scenario(fs.readFileSync(D+P[n]));const o={title:s.title,desc:s.desc,y:s.year,m:s.month,cities:[]};const L=s.lords();
for(let c=0;c<40;c++){const f=s.owner(c)&63,m=s.inCity(c),l=L.get?L.get(f):undefined;const li=typeof l==='object'&&l?(l.i??l.lord??l[0]):l;o.cities.push({c:CITY[c],cn:s.cname(c),lord:li===undefined?null:s.name(li),face:li===undefined?null:s.o(li,'face'),gov:li===undefined?null:s.name(s.gov(c)),troops:s.troops(c),off:m.map(i=>s.name(i))})}
o.n=L.size;fs.writeFileSync(n+'.json',JSON.stringify(o));console.log(n,o.title,o.y,o.m,o.n);for(const c of o.cities)console.log(c.c,c.cn,'|',c.lord,c.face,'|',c.gov,c.troops,c.off.join(' '))}
