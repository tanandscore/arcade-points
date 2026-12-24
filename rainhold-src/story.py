import json
S={
'open':[['Tam','It has rained on Calder for forty years. Not on and off. Forty years.'],['Tam','Halcyon Works keeps the storm nailed over our heads, milks the lightning out of it, and sells it back to us by the lamp.'],['Tam','They took my arm in the works when I was nineteen, then rented me a new one. I am three payments behind.'],['Tam','Tonight I have one delivery. In and out. That was the plan.']],
'bram1':[['Bram','You are late, Tam.'],['Tam','I am wet, Bram. There is a difference.'],['Bram','Is that it? The core?'],['Tam','Osk said bring it to you and keep my mouth shut. So. Here is a glowing thing I know nothing about.'],['Bram','That glowing thing is a storm heart. The first one. Halcyon stopped making them because they do not run down.'],['Tam','A lamp that never goes out. In a city that rents light.'],['Bram','Now you see why they took Osk this morning.']],
'alarm':[['Crane','Attention, Lantern Row. An unlicensed charge has been detected on your street. Stay indoors. Wardens are coming to help you.'],['Bram','Help. That is a good one.'],['Tam','Bram. How many ways out of here?'],['Bram','One. Through them.']],
'fight1end':[['Tam','That felt better than it should have.'],['Bram','Your arm. It is drinking from the heart.'],['Tam','I noticed. It tingles. I would like it to stop, and also I would like it to never stop.'],['Bram','The Row is fenced at the square end. Two breaker boxes feed it, one in the west alley, one in the east. Pull both and we walk.']],
'b1':[['Bram','One down. The other alley is further up, right hand side.']],
'b2':[['Tam','That is both. Listen to that. I have never heard the Row this quiet.'],['Bram','You are hearing the rain. It was always under there.']],
'square':[['Crane','Miss Vale. I have your file open. You owe us an arm.'],['Tam','Superintendent Crane. Come down and collect it.'],['Crane','I have a machine for that.']],
'ilse':[['Ilse','Do not hit it in the chest. Strain the joints until it staggers. Then hit it in the chest.'],['Tam','And you are?'],['Ilse','Ilse Marrow. I used to sing the storm to sleep for a living. Duck.']],
'square2':[['Bram','A Halcyon weatherwright. Give me one reason, lady.'],['Ilse','Because I helped nail that storm up there, and it has been screaming in my ears ever since.'],['Tam','Storms do not scream.'],['Ilse','This one does. The great regulator at the waterworks is the nail. Your storm heart is the only thing that can pull it out.'],['Tam','And then the rain stops?'],['Ilse','And then the rain is allowed to.'],['Bram','I have never seen the sun. What is it like?'],['Ilse','Loud. You will hate it for a minute.']],
'quay':[['Bram','I worked these docks twenty years. Half my mates went into the waterworks on a night shift and came out as an apology letter.'],['Tam','What is in there?'],['Bram','A debt engine. They call it the Reckoner. It counts you, and then it collects.']],
'quay2':[['Ilse','More of them on the water side. They have brought a caster. Take that one first.']],
'gate':[['Tam','If this goes wrong, somebody tell my landlady the window was like that when I moved in.'],['Bram','It will not go wrong.'],['Ilse','It will go wrong. We will be there when it does. That is the most anyone gets.']],
'boss':[['Crane','Balance outstanding. One arm. One heart. Four thousand and eleven nights of stolen light. Reckoner, collect.'],['Ilse','Its legs hold the charge. Break its stance and the glass will open.'],['Bram','It is only a spider.'],['Tam','Bram, it has chimneys.']],
'boss2':[['Ilse','It is drawing from the regulator. The floor will arc. Move when it glows.']],
'boss3':[['Tam','Everything we have. Now.']],
'end':[['Crane','Miss Vale. Put the heart down. Do you know what this city is without us? It is dark.'],['Tam','I have been to the dark. My neighbours live there.'],['Ilse','It is your hand, Tam. Pull the nail, or take the regulator for ourselves and light every lamp in Calder for free. We cannot do both.']],
'pull':[['Tam','Let it go home.'],['Ilse','Listen.'],['Bram','It has stopped. Tam. It has stopped.'],['Tam','Look up, Bram.']],
'keep':[['Tam','Nobody in this city pays for a lamp again. Not one.'],['Ilse','Then we hold the storm now. Remember who held it before us, and what it did to them.'],['Bram','First free night in forty years. Listen to them out there.'],['Tam','One night. Then we work out how to let it go.']],
}
B={'Tam':['Got you.','Too slow.','Stay down.','Mind the coat.','I am fine. Mostly.','Heart of the storm!','My turn.'],
'Bram':['Come here.','Dock rules!','Sit down.','On your left, Tam.','That one hurt. Do it again.','Closing time!','Ha! Good.'],
'Ilse':['Hush now.','Hold still.','Careful, it is cold.','I have you.','Breathe, Tam.','Sing for me!','As I said.'],
'Warden':['Unlicensed charge. Put it down.','Hold the line.','Citizen, you are in arrears.','Calling it in.']}
from story2 import S2,B2
from story3 import S3,B3
from story4 import S4,B4
from story5 import S5,B5
S.update(S2); B.update(B2); S.update(S3); B.update(B3); S.update(S4); B.update(B4); S.update(S5); B.update(B5)
if __name__=='__main__':
    V=json.dumps(dict(s=S,b=B)); open('web/public/story.json','w').write(V); L=[]
    for k in S.values(): L+=k
    for w,l in B.items(): L+=[[w,t] for t in l]
    json.dump(L,open('vo/lines.json','w')); print(len(L),sum(len(t) for _,t in L))
