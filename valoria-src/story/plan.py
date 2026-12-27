import re,sys
ACTS=[
("The Stair","Outer palace, gold evening","Step back / Stand","Sera climbs out of the Well to take her brother home. She has one night before the Regent finds out.",[
"The Regent's Stair|climb|30|Up the broken outer stair and over the well. The colonnade falls away behind her while she runs it.|The Regent, from a high window: \"Bring me her shadow. You may leave the girl.\"",
"The Hall of Honeycomb|puzzle|35|Climb a forest of columns, drop cart-sized lamps on sleeping guards, get out as the vault comes down.|The last guard kneels, to the shadow.",
"The Court of Quiet Water|sneak|30|Night, a black pool, archers above. Swim under their arrows; the hall floods and she runs the walls.|She has no reflection. Her shadow has one.",
"The Kitchens Below|fight|30|Knives, boiling oil, a fire that spreads while you fight. Three ways out and only one is not burning.|The dogs bark at her, and never at the shadow.",
"The Seamstresses|climb|30|Swing on silk through a loom room the size of a church, every loom running.|They have sewn her burial dress. It has been worn.",
"The Huntress|chase|35|First meeting with Isolde Marr, who tracks Sera over the roofs at sunset. You cannot win. You can only be faster.|Isolde finds a dropped button, smiles, and lets her go.",
"The Gaoler's House|puzzle|40|Moving cages, chains, a prison built as one great clock. Free four prisoners; which four is up to you.|His book: \"One girl in. Two things out.\"",
"The Orchard on the Roof|explore|30|Wind, storm, gliding on a torn banner between hanging gardens.|First sight of the lower city, on fire.",
"The King's Corridor|escape|30|Every trap so far, all at once, with the corridor closing behind.|A child's drawing: Sera, coloured in black.",
"Nadira|duel|30|Her old teacher. A long duel over three roofs that you are meant to lose, unless you are very good.|\"You move like her. That is what frightens me.\"",
"Two Gaolers|boss|35|One man, two bodies, chained together. Your shadow must hold one while you fight the other.|He laughs: \"There is no boy up there, girl.\"",
"An Empty Bed|chase|35|The bed is warm and empty. The whole Stair breaks and you go down it, faster than you climbed.|A stranger's hand catches her: \"I can get you out. It will cost you.\""]),
("The Bazaar Under Cloth","Market quarter, coloured shade and dust","Point: it shows a way she has missed","Hunted, broke and hiding among people who hate the palace, Sera needs a crew.",[
"Corin's Price|escape|35|Out through the tanners' yards with the city gates closing one after another.|The price is a name. She gives the wrong one, and a man is arrested for it.",
"The Kitchen of Mother Osk|explore|25|Your home from now on. Earn a bed: carry the news to six stalls without being seen.|Under the floor: a map of the Well, drawn by someone who has been inside.",
"The Man They Took|heist|45|Get the wrongly arrested man out of the garrison. In by the roof, out by the front door.|He does not thank her. He joins.",
"The Weighing House|puzzle|35|A vault that opens by weight. Your shadow weighs nothing. Or so you thought.|It weighs exactly what Sera weighs.",
"Dye Day|fight|30|A running fight through the dye pits. Each colour does something different to armour.|Isolde's hawk takes the map.",
"The Hawk|chase|35|Chase a bird over a whole quarter to get the map back.|The hawk was leading her. The trap closes.",
"Under the Awnings|sneak|35|Crawl out through a market full of soldiers, over cloth that shows every footstep.|The shadow points at Corin, and does not lower its hand.",
"The Ropemakers' Strike|siege|40|Hold a street for a night. You choose what to block and who stands where.|At dawn there are half as many people. Their names go on the kitchen wall.",
"Salt and Silver|heist|45|Rob the Regent's tax ship of the air while it is flying.|The chests are full of children's shoes.",
"The Lamplighter's Route|climb|30|Light forty lamps over the roofs before the patrol walks the same streets.|From above, the lamps spell a warning.",
"The Ropemaker|boss|40|She fights from above, and the whole roof of the market is her web. Cut the wrong rope and you fall with it.|\"Ask your friend who pays him.\"",
"Corin's Letter|story|25|Follow Corin through the rain. Read what he wrote. Confront him, use him, or say nothing.|He writes where she sleeps every night. Last night he wrote a lie."]),
("The Turning Library","A tower whose rooms move","Write: it leaves marks on walls","The map says a page is missing from the palace library. Somebody tore it out to protect her, or to use her.",[
"The Door With No Handle|puzzle|35|Get into a tower where the rooms change places every few minutes.|The door opens from inside. Nobody is there.",
"The Blind Reader|explore|30|Brother Anselm knows every shelf by touch. Bring him three books from rooms that will not stay still.|He touches her face, and goes quiet.",
"The Silent Floor|sneak|35|No sound at all or the guards wake. Every pan, bird and loose tile is against you.|The shadow makes the noise. On purpose.",
"Falling Shelves|chase|30|The library closes on her like teeth.|Written on the wall in soot: DO NOT TRUST THE MIRROR.",
"The Room of Maps|puzzle|35|A floor map of Valoria that moves the real rooms. Turn the city to make a road.|There is a tenth level on the map. Nobody has ever gone there.",
"Ink|fight|30|Fight in a hall flooding with ink, where only the shadow can be seen.|The first word it writes to her: RUN.",
"The Copyists|heist|40|Swap a page of the Regent's own diary while forty clerks copy it.|The Regent's handwriting is the same as her mother's.",
"The Fire Question|story|30|Isolde sets the library alight to flush her out. Save the books, the readers or the way out. You get two.|What burns stays burned for the rest of the game.",
"The Index|boss|40|A guard made of forty guards, and it knows the name of every move you have used on it.|It was guarding one page.",
"The Climb Inside the Clock|climb|35|Up through the works that turn the tower, while they turn.|Corin is at the top, bleeding. He came to warn her.",
"What Was Torn Out|puzzle|30|Put the page together from pieces hidden in twelve rooms.|\"It gives back two. Only one is true.\"",
"The Tower Leans|escape|35|The tower comes down, slowly at first, and you go down through it.|Isolde is waiting at the bottom, alone, with one question: \"Which one are you?\""]),
("The Cisterns","Flooded dark, green light","Swim apart: two places at once","If only one is true, the proof is in the water under the city. So is everything else the city threw away.",[
"Below the Market|explore|35|By boat through drowned streets that nobody admits exist.|A light goes on in a house under the water.",
"Hold Your Breath|climb|30|Water rises and falls. Air is where you left it, or not.|The shadow does not breathe out bubbles. Neither does she.",
"The Eel Market|story|30|Smugglers, false names, a card game you can cheat at with a shadow.|She wins a bracelet she already owns.",
"Two Doors|puzzle|40|First full mission playing both of them in two places at the same time.|The shadow waits at the wrong door. It wants her to see something.",
"The Drowned Garrison|fight|35|The dead stand up under the water and fight slowly, all together.|They fall in line behind the shadow.",
"The Water Rises|chase|35|A flood climbs a tower. So do you. It is quicker.|At the top: Isolde, on a rope, holding out a hand.",
"A Truce of One Night|escape|40|Sera and Isolde have to get out together. She is very good. She is also taking notes.|From now on she blocks the ways you use most.",
"The Pump House|sneak|35|Turn the pumps against the palace without the crew hearing.|The pumps were keeping something down.",
"The Bell Under the Water|heist|40|Lift a cathedral bell out of a flooded vault without letting it ring.|It rings.",
"The Drowned Choir|boss|40|Twelve singers, one voice. Sound is the weapon. You fight in silence.|They sing her childhood song with one word different.",
"Mother's House|explore|30|Her family home, whole, at the bottom of the lake.|One bed was slept in. The other was only drawn on the wall.",
"The Bracelet|story|30|Down to the last step, where the water goes black.|On the bottom: a girl's body, wearing her bracelet."]),
("The Eight Breaths","Inside the Well","Speak","She goes back into the only place she swore never to see again, to find out who came up.",[
"Down the Rope|climb|40|The first way down. Everything you have learned, backwards.|The rope is cut from above. By Corin, or by someone wearing his coat.",
"The Shelf of Lost Things|explore|35|A beach of everything Valoria ever dropped. Some of it is alive.|A dog without a bark that loves her at once. It joins you.",
"The Faceless Coins|puzzle|35|Trade with the Well. It gives you anything. Choose what it keeps.|What you gave is really gone, for the rest of the game.",
"The Regent's First Rope|story|30|Play as Ysmene, twenty years ago, on the worst night of her life.|She went in for the same reason as Sera.",
"Things With Her Voice|sneak|35|The dark calls in the voices of people you know. One of them is really there.|It was Corin. He heard everything.",
"The Hall of Other Seras|fight|40|Every wrong copy the Well has made of her, one after another.|The last one begs. Kill it, free it, or give it your name.",
"The Eighth Breath|puzzle|35|Rooms that only exist for eight breaths at a time.|The shadow stops copying her.",
"Nothing Below|chase|35|The Well gives everything back at once, and all of it is coming up behind you.|She falls. The shadow catches her.",
"The Night She Fell|story|30|Play the real fall, three nights ago, from the other side.|Two hands on the edge. Only one was warm.",
"Herself|duel|40|Your shadow fights you with everything you have done in this game, learned from how you really play.|You cannot win. You have to stop.",
"The Conversation|story|25|They sit down. It speaks for the first time.|**\"You are standing in my place.\"**",
"Up, Together|escape|40|The first climb where you may play either of them, and change over in mid-air.|In the first daylight, Sera's hand is slightly see-through."]),
("The Ice Garden","Winter gardens, white and red","Trade places","The secret is out. Each day the real girl grows stronger, and Sera fades. Neither wants the other to die.",[
"White|climb|30|Frozen waterfalls, thin ice, breath that gives you away.|Footprints in the snow. Only one set.",
"The Girl Who Was Real|explore|35|First full mission as Eight. She is stronger, slower and has forgotten how doors work.|She eats an orange and cries. Sera has never tasted one.",
"The Glasshouse|sneak|35|A palace of glass with a hundred gardeners who hear everything.|Tavin's voice from a flower.",
"The Wedding of Ice|heist|45|A masked ball. Two girls, one invitation, one face.|The Regent dances with the wrong one, and knows it.",
"The Avalanche of Glass|chase|35|The whole glasshouse comes down the mountain. You are in front of it.|Isolde goes under. You can go back for her. It costs you.",
"Wolves|fight|35|Night on the ice, a small fire, and what comes to the edge of it.|The wolves were driven here by something behind them.",
"The Frozen Army|puzzle|40|Ten thousand soldiers under the ice. Wake the right one.|He remembers how the Well was made.",
"A Name for Her|story|25|Eight wants her own name back. Sera has been using it.|You choose who is called Sera from now on.",
"The Red Maze|escape|35|A hedge maze that moves towards you.|In the middle: a small grave, freshly dug, with no name on it.",
"The Hunting Lodge|siege|40|Isolde and the crew are trapped with you. Three waves, one night.|The hunt is not for Sera. It is for Eight.",
"Nadira's Last Lesson|duel|40|A real duel this time. She taught one of them. She fights the other.|She kneels, to the shadow.",
"What Nadira Saw|story|30|Why she went into the Well by choice, and what she swore there.|\"The boy is not asleep. He is holding the door.\""]),
("The Lower City Rises","Streets, fire, rain","Carry: it can hold a person","The people have had enough. Sera wanted her brother back. Now she has an army that thinks she is a queen.",[
"First Stone|fight|30|A bread queue becomes a rising. Your words decide how it starts.|The first stone is thrown by the man you freed, or nobody.",
"Barricades|siege|40|Build and hold four streets with what you have collected and who you have saved.|People from your earlier side stories turn up. Or do not.",
"The Bridge of Lamps|chase|35|A burning bridge with families on it. Carry who you can.|You cannot carry everyone. The game remembers who.",
"The Armoury|heist|45|Steal ten thousand swords in one night without a shot.|The crates are marked with Corin's family name.",
"Corin Hale|duel|35|The truth, on a roof, in the rain. Fight him, forgive him or let Eight decide.|He is dying of the Well. He has been from the start.",
"Rats and Kings|sneak|35|Through the sewers into the court while the city burns above.|The court is empty. They left weeks ago.",
"The Bell Tower|climb|35|Climb the tallest tower in the city while it is being shot at.|She rings it. Every Hollow in the city stops, and turns to look at her.",
"The Hollow Remember|fight|40|Fight beside the empty suits for the first time.|Dannic says his own name.",
"The Gaoler, Again|boss|40|What is left of him is mostly chain.|He asks her to tie the last knot.",
"Three Fires|puzzle|40|Three places need you. You have two bodies and one hour.|One of them burns whatever you do. You choose which.",
"The Trial of Sera Vane|story|30|The rising puts her on trial for being a thing from the Well. Everyone you met gives evidence.|What they say is what you did.",
"Who Leads|escape|35|Out through a city that has just chosen: Osk, Corin, Nadira, Eight or nobody.|The palace opens its gates. All of them. Nobody comes out."]),
("The Machine","The engine that holds the Well shut","Many: four shadows for ten breaths","Under the palace is an engine as big as a mountain. It is failing, and a small boy is part of it.",[
"The Open Gate|explore|35|Walk into an undefended palace. It is much worse than guards.|Every clock in it is counting down to the same minute.",
"Teeth|climb|40|Up through moving wheels the size of houses.|Children's shoes, thousands, in neat rows.",
"The Oil Dark|sneak|35|Things live in the engine. They are blind. They are listening for heartbeats. Only one of you has one.|Sera learns which.",
"Four of Her|puzzle|40|Four shadows, four levers, ten breaths.|One of the four does not go away afterwards.",
"The Engine Runs Backwards|chase|40|Everything you have just climbed starts turning the other way.|Time slips. For a moment, the falling stair of chapter one, seen from below.",
"The Feeders|fight|35|The people who feed the machine, and what they feed it.|They are proud of it. They have saved the city every night for forty years.",
"The Boy in the Wall|story|30|Tavin, awake at last, for eight minutes.|\"Do not let her stop it. And do not let me stop.\"",
"Unpicking|heist|45|Take a living child out of a running engine, one wire at a time.|He asks to be put back.",
"The Fourth Shadow|duel|35|The one who stayed wants a life too. She is not wrong.|You let her go. You will see her again.",
"The First Builder|boss|45|The man who dug the Well. He is most of the room.|\"I was only trying to get my daughter back.\"",
"One Minute to Midnight|siege|40|Hold the engine together with your own two bodies while the crew repairs it.|It holds. It needs someone to stay.",
"The One Who Stays|escape|35|You choose who holds the Well while the others run. That person is out of the game until the end.|The gold on the palace walls begins to run."]),
("The Gilded Rooms","The heart of the palace, all gold","Silence: the shadow can stop time","Only Ysmene Aurel is left between Sera and an answer. She has been waiting, and she has laid a table.",[
"Gold Rain|chase|35|Melting gold comes down the halls.|It stops in front of her in the shape of a door.",
"Dinner|story|35|Sit down with the Regent. Every answer you give changes the fights to come.|She serves oranges.",
"The Hall of Husbands|puzzle|35|Nine portraits, nine locks, one true story.|The ninth portrait is Sera's mother.",
"The Still Room|sneak|35|A room where time has stopped. Do not touch the people.|One of them blinks.",
"The Queen's Guard|fight|40|The best fighters in the game, one at a time, then all of them.|Under the last helmet: Isolde's sister.",
"Isolde's Choice|duel|35|She fights beside you or against you. It depends on eight things you have done since act one.|She never misses. This time she does.",
"The Mirror Suite|puzzle|40|Every mirror shows a different ending. Only one shows both of you.|A third girl is standing in all of them.",
"The Burned Wing|explore|30|Where Ysmene lost her face, her child and her fear.|She burned it herself.",
"The Treasury of the Well|heist|45|Everything the Regent has traded away, kept in jars. Steal back one thing.|Whose, is up to you.",
"The Roof of the World|climb|40|The highest climb in the game, up the outside, in the storm.|From the top you can see chapter one. Someone is climbing it.",
"Ysmene Aurel|boss|50|Three fights in one, and she never lies in any of them.|\"I was right about nearly everything. Be better.\"",
"The Door Opens|escape|35|The Well wakes up. The palace starts to fall into it, room by room, in the order you visited them.|She does not run up. She runs down."]),
("The Bottom","Below every place you have been","One","Down, through ten acts of falling rooms, to whatever has been keeping things.",[
"Everything Falls|chase|40|Down through the whole game: the ring, the bazaar, the library, all falling beside you.|She lands in the terrace of chapter one, upside down.",
"The People You Lost|explore|35|Everyone who died because of you is here. They are not angry.|One of them gives you what they were carrying.",
"The Beast of Small Things|fight|40|Made of everything the city was ashamed of.|It is wearing a crown.",
"Sera's Last Day|story|30|One perfect ordinary morning that never happened. You may stay as long as you like.|There is a door. It is not locked.",
"Eight's Way|climb|40|The hardest climb in the game, played as the real girl, remembering.|She was pushed.",
"The One Who Pushed|sneak|35|Follow a memory without being seen by it.|You have known them since act two.",
"No Shadows|puzzle|40|The powers go, one by one. Do it with your hands.|Only one pair of footsteps again.",
"The Third Girl|duel|40|The one from the mirrors, the fourth shadow, grown. She has every power you gave up.|She is the only one of you who is not afraid.",
"What the Well Kept|boss|50|It has kept a piece of everybody. It is lonely, and it is very large.|It asks what you would like back.",
"Eight Breaths|puzzle|30|One last room. Eight breaths long. You will see it many times.|Both hands on the edge.",
"Up|chase|45|The last climb, both girls, no stops, with everyone you saved holding the rope.|The dusk of the very first minute of the game.",
"Nobody Climbs Out|story|30|The ending you have earned.|A hand comes over the edge of a terrace."]),
]
SIDE="""Dannic's Mother|1|Bring a helmet home, and decide what to say.|explore
The Lamp Thief|1|A boy steals lamps to keep something in his cellar asleep.|sneak
Four Thousand Cells|1|Someone has been counting the honeycomb for thirty years. The count is wrong today.|climb
The Cook's Revenge|1|Poison one dinner among a hundred, or stop it.|heist
The Deaf Bellringer|1|She feels each bell in her teeth. One of them is lying.|puzzle
The Prisoner Who Would Not Leave|1|He is safer inside. Find out from what.|story
A Coat for Winter|2|A tailor makes coats for people who have not died yet.|story
The Fair Fight|2|Win a street tournament without using your shadow. People are watching for it.|fight
The Spice Clock|2|Tell the time by smell to rob a man who trusts no clock.|heist
Two Weddings|2|Same bride, same hour, two sides of the market.|chase
The Man With Corin's Face|2|He owes money everywhere. So does Corin.|sneak
Osk's Debt|2|What the kitchen really costs, and who pays it.|siege
The Roof Children|2|Nine orphans, one leader, a war with the pigeons that turns serious.|chase
Overdue|3|Return a book that has been missing for ninety years. It does not want to go.|puzzle
The Poet's Alibi|3|His best poem proves he is a killer. He did not write it.|story
The Room That Never Came Back|3|A reader went into a moving room last spring.|climb
Marginal Notes|3|Two people have been in love for years in the edges of one book.|explore
The False Anselm|3|There are two blind librarians. One can see.|sneak
The Ferryman's Son|4|He has been rowing in circles since the flood. So has his father.|explore
Below the Waterline|4|A sunken theatre still gives one show a night.|sneak
Clean Water|4|Choose which half of the quarter drinks.|puzzle
The Eel Queen|4|She wants a rival fed to the eels. The rival wants the same.|fight
The Dog Without a Bark|5|Find what the Well kept from him.|explore
A Letter to the Living|5|Carry forty messages up from the shelf of lost things.|chase
The Wrong Sera|5|If you freed the copy, she is living your life rather well.|duel
The Cartographer of Nothing|5|He is drawing the bottom from memory. He is nearly done.|puzzle
The Gardener's Glass Daughter|6|She must not get warm.|escape
Isolde's Hawk|6|It has turned up at your window, hurt, without her.|climb
The Last Bear|6|A hunt you are allowed to refuse.|story
Skates|6|A race on thin ice for a very stupid prize that turns out to matter.|chase
The Baker's War|7|Two bakeries, one flour store, a rising in between.|siege
The Judge Who Was Fair|7|The mob wants him. He sent Corin's brother to prison.|escape
Fire Watch|7|One night with the bucket chain, and the man who lights them.|chase
Names on the Wall|7|Finish the list in Osk's kitchen. Some of the names are wrong.|story
The Night Shift|8|A feeder wants out of the machine. His wife does not.|sneak
Spare Parts|8|Somebody is building a girl.|puzzle
The Clock That Runs Early|8|It strikes one minute before anything terrible.|heist
The Gilder|9|She paints the Regent's face each morning. She has thought about the knife.|story
The Understudy|9|There are six false Regents. One has got used to it.|duel
Oranges|9|Where they come from, in a city above the clouds.|explore"""
SHAFT="A Coin's Face,A Dog's Bark,The Colour Green,A Bride's Name,Tuesday,The Weight of a Bell,Forty Birthdays,A Judge's Doubt,The Smell of Rain,One Left Hand,The Last Page,Somebody's Laugh,A River,The North Wind,A Promise,The Word for Sorry,A Key's Lock,Three Good Dreams,A Mirror's Patience,The Sound of the Sea,A Small War,The Tenth Commandment of Osk's Kitchen,Tavin's Lullaby,The Other Shoe".split(',')
HUNT="The Weeping Suit (it only moves while you look away),Old Two-Blades (blocks everything you did in your last fight),The Carter (a prison wagon with a man inside it),Sister Quiet (you never hear her; watch the birds),The Tallest Guard in Valoria (climb him),The Bridge Troll of Rope Street (he charges a fair toll),The Lantern Twins (one lit and one dark; only the dark one can be hurt),Captain Nobody (looks exactly like you),The Cook (is winning),The Glass Archer (shoots at reflections),The Unpaid (six men who want wages rather than blood),Little Mercy (a child's suit; it must not be hit),The Diver (drags you under),The Bell Head (deafens; fight by sight alone),The White Hound (hunts the shadow and never you),Lady Rust (whatever she touches breaks),The Duellist of the Ninth Step (will only fight fair),The Furnace (cannot be touched),The Echo (it has eight breaths too),The First Hollow (the only one who remembers all their names)".split(',')
H2=[r for r in HUNT]
VAULT="The Regent's Wine|1|Rob a party you are a guest at|40;The Ninth Bank|2|A bank inside another bank|45;The Chained Book|3|Steal a book that screams|45;The Sunken Mint|4|A robbery under water with one breath of air|45;What the Well Was Paid|5|Rob the Well. It notices|50;The Ice Crown|6|It melts if you are slow|45;The People's Money|7|Rob your own side, for a good reason|45;The Golden Hour|9|Every friend you have, one safe, sixty minutes on a real clock|60".split(';')
def h(m): return f"{m/60:.1f}"
main=0; rows=[]; tot=[]; bad=[]; kinds={}
for i,(n,pl,pw,q,ms) in enumerate(ACTS,1):
    t=0; prev=None; out=[]
    assert len(ms)==12,(n,len(ms))
    for j,m in enumerate(ms,1):
        a,k,mi,w,e=m.split('|'); mi=int(mi); t+=mi; kinds[k]=kinds.get(k,0)+1
        if k==prev: bad.append((i,j,k))
        prev=k; out.append(f"| {i}.{j} | **{a}** | {k} | {mi} | {w} | {e} |")
    main+=t; tot.append(t); rows.append((n,pl,pw,q,t,out))
S=[l.split('|') for l in SIDE.split('\n')]; side=len(S)*30; sh=len(SHAFT)*20; hu=len(HUNT)*20; va=sum(int(v.split('|')[3]) for v in VAULT); allm=main+side+sh+hu+va
print('main',main/60,'side',len(S),side/60,'shafts',len(SHAFT),sh/60,'hunts',len(HUNT),hu/60,'vaults',va/60,'TOTAL',allm/60,'bad',bad,kinds,tot)
v1=open('bible_v1.md').read(); script=v1[v1.index('## 7. The script'):v1.index('## 8. Order')].replace('## 7. The script','## 9. The script: first three missions').rstrip().rstrip('-').rstrip().replace('### Chapter 1. ','### Mission 1.1. ').replace('### Chapter 2. ','### Mission 1.2. ').replace('### Chapter 3. ','### Mission 1.3. ')
O=[]; p=O.append
p(open('head.md').read().format(total=h(allm),main=h(main),side=h(side),ns=len(S),sh=h(sh),nsh=len(SHAFT),hu=h(hu),nh=len(HUNT),va=h(va),nv=len(VAULT),n=120+len(S)+len(SHAFT)+len(HUNT)+len(VAULT)))
p("## 5. The main road: 120 missions\n\nTimes are minutes for a first play by an ordinary player. No two missions in a row are the same kind.\n")
for i,(n,pl,pw,q,t,out) in enumerate(rows,1):
    p(f"### Act {i}. {n} ({h(t)} hours)\n\n*{pl}. New power: {pw}.*\n\n{q}\n\n| | Mission | Kind | Min | What you do | It ends on |\n|---|---|---|---|---|---|\n"+'\n'.join(out)+'\n')
p(f"## 6. Everything off the main road\n\n### {len(S)} stories of the city ({h(side)} hours, 30 minutes each)\n\nEach has a choice, and each one comes back later: at the barricades (7.2), at the trial (7.11) and on the last rope (10.11).\n\n| Story | From act | Kind | What it is |\n|---|---|---|---|\n"+'\n'.join(f"| **{a}** | {b} | {k} | {c} |" for a,b,c,k in S)+'\n')
p(f"### {len(VAULT)} great robberies ({h(va)} hours)\n\nPlan it, pick your crew, do it, and live with who you left behind.\n\n| Robbery | From act | Min | The catch |\n|---|---|---|---|\n"+'\n'.join("| **{0}** | {1} | {3} | {2} |".format(*v.split('|')) for v in VAULT)+'\n')
p(f"### {len(SHAFT)} deep shafts ({h(sh)} hours, 20 minutes each)\n\nHidden climbs down the Well, each built on one idea used nowhere else. At the bottom of each is one thing the Well once kept. Bring back all {len(SHAFT)} and the fifth ending opens.\n\n"+', '.join(SHAFT)+'.\n')
p(f"### {len(HUNT)} hunts ({h(hu)} hours, 20 minutes each)\n\nTrack it, learn its trick, beat it.\n\n"+'\n'.join('- '+x[0].upper()+x[1:] for x in HUNT)+'\n')
p(open('tail.md').read()); p(script); p(open('end.md').read())
open('valoria-story-bible.md','w').write('\n'.join(O)); print(len('\n'.join(O).split()))
