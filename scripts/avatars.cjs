// Optional build step only. Run with Node and @napi-rs/canvas from the repository root.
const {createCanvas,Path2D}=require('@napi-rs/canvas');
const fs=require('node:fs');
const surface=createCanvas(540,540);
const g=surface.getContext('2d');
g.lineCap='round';
g.lineJoin='round';
const ink='#152e53',blue='#225bcf',gold='#ffd35d',cream='#fff8e8',red='#d85031',green='#007d65',white='#ffffff',dark='#172541';
function rr(x,y,w,h,r,c,s='',l=2){g.beginPath();g.roundRect(x,y,w,h,r);fill(c,s,l)}
function fill(c,s,l=2){if(c){g.fillStyle=c;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=l;g.stroke()}}
function oval(x,y,a,b,c,s='',w=2){g.beginPath();g.ellipse(x,y,a,b,0,0,2*Math.PI);fill(c,s,w)}
function path(p,c='',s='',l=2){const a=new Path2D(p);if(c){g.fillStyle=c;g.fill(a)}if(s){g.lineWidth=l;g.strokeStyle=s;g.stroke(a)}}
function portrait(x,y,student,t,vol,active){
const hair='#22283e',skin=student?'#eaa076':'#c97c55',shade=student?'#ca7856':'#a95941',coat=student?'#ed673f':'#3468bf';
g.save();g.translate(x,y);g.scale(student?1:-1,1);g.translate(0,Math.sin(3*t+(student?0:2))*2);
if(student){oval(-65,-55,42,55,hair,ink,4);oval(-77,-89,34,32,hair,ink,4);oval(-67,-54,36,9,gold);oval(-13,-16,89,96,hair,ink,4)}
path('M-113 121 Q-110 71 -53 64 L-27 55 H27 L53 64 Q110 71 113 121 Z',coat,ink,5);
rr(-28,29,55,59,20,skin,ink,4);path('M-26 51 Q-10 74 26 60 L26 39 L-26 36Z',shade);
if(student){path('M-55 66 Q-38 101 0 102 Q40 101 53 66 L28 58 Q6 89 -28 58Z','#ffb459',ink,3);path('M-21 101 v15 M22 101 v15','',cream,4)}
else {path('M-32 57 L0 83 L31 57 L45 65 L26 99 L0 84 L-27 99 L-49 66Z',white,ink,3);path('M0 86 v33 M-70 94 h22','',cream,3);oval(8,105,3,3,white)}
g.translate(0,active?Math.sin(t*9)*1.6:0);g.rotate(active?Math.sin(t*3)*.027:-.045);
if(!student)rr(-82,-108,158,126,45,hair,ink,4);
for(let a of [-1,1]){oval(a*72,1,15,20,skin,ink,4);oval(a*73,1,7,10,shade);if(student)oval(a*73,19,6,7,gold,ink,2)}
path('M-70 -41 Q-71 -98 0 -98 Q72 -96 73 -33 L71 2 C69 86 -62 89 -69 5Z',skin,ink,4);
if(student){path('M-72 -5 Q-54 -28 -49 -57 Q-12 -28 45 -54 L21 -59 Q58 -59 70 -15 Q100 -102 18 -116 Q-83 -129 -72 -5Z',hair,ink,4);path('M-53 -73 Q-25 -105 13 -97 M-40 -69 Q-17 -79 6 -79','','#454863',5);path('M-57 -68 L-42 -53','',gold,6)}
else{path('M-71 -17 L-82 -79 Q-109 -125 -45 -114 Q14 -150 61 -111 Q95 -84 67 -28 L49 -73 Q18 -50 -43 -67Z',hair,ink,4);path('M-56 -89 Q-26 -113 10 -104 M-49 -81 Q-22 -90 4 -86','','#555972',5);path('M-69 -12 L-62 20 Q-48 41 -30 29 Q0 16 32 29 Q50 39 65 6 L71 -12 Q76 64 5 70 Q-70 69 -69 -12Z','#343046')}
const blink=((t+(student?.7:1.9))%3.1)<.13;
for(let a of [-1,1]){
let u=32*a;
path('M'+(u-15)+' '+(-29-(student&&active?5:0))+' q15 -9 29 0','',hair,6);
if(!blink){oval(u,-8,13,15,white);oval(u+4,-8,8.5,12,hair);oval(u+6,-12,3.2,3.2,white)}
else path('M'+(u-11)+' -6 q11 7 22 0','',hair,4);
if(student){oval(u*1.48,12,11,5,'#db7e64')}
else rr(u-26,-26,52,40,13,'',dark,4.5);
}
if(!student)path('M-6 -11 Q0 -16 6 -11 M-59 -12 L-71 -15 M59 -12 L71 -15','',dark,4);
path('M5 -2 L9 11 L2 13','',shade,3);
if(!student)path('M-28 27 Q-14 11 1 19 Q21 12 33 29 Q9 24 2 28 Q-9 22 -28 27',hair);
if(vol<.12)path('M-13 34 Q3 46 19 33','',student?dark:'#ffdeb2',3.8);
else{let w=9+vol*10+Math.sin(t*23)*3,h=4+11*vol;oval(3,37,w,h,'#471e39',dark,2);oval(3,37+h*.52,w*.63,h*.34,'#f58985');if(w>14)rr(3-w*.65,37-h*.73,w*1.3,h*.4,3,white)}
g.restore()}

for (const student of [true,false]) {
  const name=student?'mira':'dev';
  for (const blink of [0,1]) {
    for (const [mouth,level] of [0,.36,.64,.96].entries()) {
      g.clearRect(0,0,540,540);
      g.save();
      g.scale(2,2);
      portrait(135,141,student,blink?(student?2.43:1.23):0,level,false);
      g.restore();
      fs.writeFileSync('assets/avatars/'+name+'-'+blink+'-'+mouth+'.png',surface.toBuffer('image/png'));
    }
  }
}
