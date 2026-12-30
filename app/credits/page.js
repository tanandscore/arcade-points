import LegalPage, { LegalSection } from "@/components/store/LegalPage";

export const metadata = {
  title: "Credits",
  alternates: { canonical: "/credits" },
  description: "The artists whose 3D car models appear in Midnight Burn, and the licence they are shared under.",
};

// Every car in Midnight Burn is a model made by an independent artist and shared under the Creative Commons Attribution 4.0 licence (CC BY 4.0).
// The licence asks us to name the artist and the work, link the licence, and say if we changed it. This page does that.
const SOLDIERS = [
  ["Tm Phoenix V2 - characters (CC BY 4.0)", "ErhanMatur", "Nightfall soldier"],
  ["csgo terrorist characters (CC BY 4.0)", "ErhanMatur", "Nightfall soldier"],
  ["German KSK operator - rigged (CC BY 4.0)", "42manako", "Sentinel soldier"],
];
const GUNS = [
  ["HK MP5 (CC BY 4.0)", "spelunkygamer12", "Hawk MP"],
  ["MP5 sub machine gun (CC BY 4.0)", "Team-Panda", "Reaper SMG"],
  ["Sub machine gun (CC BY 4.0)", "Liam kendall", "Scorp SMG"],
  ["Pistol (CC BY 4.0)", "SINNIK", "Viper"],
  ["Low-poly Desert Eagle (CC BY 4.0)", "TastyTony", "Jackal .50"],
  ["AK47 (CC BY 4.0)", "wburton", "Ironwood AK"],
  ["Low-poly AK-105 Kochevnik bullpup (CC BY 4.0)", "notcplkerry", "Nomad-105"],
  ["Sunda Mk2 300 bullpup (CC BY 4.0)", "ErhanMatur", "Dune Mk2"],
  ["Gun M4A1 (CC BY 4.0)", "Ivan008", "Warden M4"],
  ["Low-poly M16A4 (CC BY 4.0)", "LowPolyCount", "Guardian A4"],
  ["Low-poly SA80 assault rifle (CC BY 4.0)", "LowPolyCount", "Lionheart L85"],
  ["Low-poly AUG A1 (CC BY 4.0)", "TastyTony", "Alpine AUG"],
  ["Gun (CC BY 4.0)", "Dries Deryckere", "Ranger Carbine"],
  ["Modern sniper (CC BY 4.0)", "Vlasov Daniil", "Longshot Sniper"],
  ["Sniper rifle futuristic (CC BY 4.0)", "trolosqlfod", "Ghost-X"],
  ["HK G28 sniper rifle (CC BY 4.0)", "trolosqlfod", "Marshal G28"],
];
const PROPS = [
  ["LowPoly SciFi Containers Pack (CC BY 4.0)", "Raoul_in_Red", "Crates and cargo containers in Skyguard's street fights"],
  ["Maple trees pack, lowpoly, game ready, LODs (CC BY 4.0)", "LOLIPOP (sketchfab.com/lolipop_1707)", "The maple forest around the castle in Spellwright"],
];
const GAME_ART = [
  ["Garage/Showroom Vr ready (CC BY 4.0)", "matteo.pascale (sketchfab.com)", "Midnight Burn: the career garage (resized, textures compressed)"],
  ["Realistic Animated Bear (CC BY 4.0)", "WildMesh 3D (sketchfab.com/WildMesh_3D)", "Ardenfall: the forest bears"],
  ["Bearded man, low poly animated (CC BY 4.0)", "Agor_ (sketchfab.com)", "Mirewatch: the hunter"],
  ["Farmer (CC BY 4.0)", "LxNazarov (sketchfab.com)", "Mirewatch: villagers"],
  ["Low-poly City Buildings (CC BY 4.0)", "smooth998 (sketchfab.com)", "Skyguard: the city"],
  ["Armored King (CC BY 4.0)", "Calviking073 (sketchfab.com)", "Ardenfall: the hero"],
  ["Calibur (CC BY 4.0)", "MooKorea (sketchfab.com)", "Ardenfall: knights and villagers"],
  ["Realistic Animated Elk (CC BY 4.0)", "WildMesh 3D (sketchfab.com/WildMesh_3D)", "Ardenfall: the elk herds"],
  ["oak trees (CC BY 4.0)", "DJMaesen (sketchfab.com/bumstrum)", "Ardenfall: the forest"],
  ["Thatched rural houses (CC BY 4.0)", "massive-graphisme (sketchfab.com/massive-graphisme)", "Ardenfall: the village of Elmwick"],
  ["Old Wooden Barn (CC BY 4.0)", "Blenderust (sketchfab.com/narighillya)", "Ardenfall: village barns"],
  ["OLDER CASTLE RUINS (CC BY 4.0)", "bradley-hargraves (sketchfab.com/bradley-hargraves)", "Ardenfall: the temple gate; Mirewatch: the drowned chapel"],
  ["Stone Bridge (CC BY 4.0)", "xplanepilot (sketchfab.com/xplanepilot)", "Ardenfall: the old bridge shrine"],
  ["Stone Pack (CC BY 4.0)", "ashkan.fancy (sketchfab.com/ashkan.fancy)", "Ardenfall: boulders"],
  ["Wolf Spider, rigged (CC BY 4.0)", "Dreaming In Alternation 27 (sketchfab.com/DreamingInAlternation27)", "Mirewatch: the marsh spiders"],
  ["Fishing Hut (CC BY 4.0)", "Artyooooom (sketchfab.com/Artyooooom)", "Mirewatch: the stilt huts"],
  ["Free cliff rock (CC BY 4.0)", "Kwinto (sketchfab.com/kwinto)", "Mirewatch: the bone hollow spires"],
  ["Grave Stone Collection (CC BY 4.0)", "Kigha (sketchfab.com/Kigha)", "Mirewatch: graveyards"],
  ["Tombstones (CC BY 4.0)", "Tiago Lopes (sketchfab.com/drobluda)", "Mirewatch: barrows"],
  ["Medieval Tavern (CC BY 4.0)", "Andy Woodhead (sketchfab.com/Andywoodhead)", "Mirewatch: Mother Quill's workshop"],
  ["Leafy grass, castle brick, brown planks, willow bark, mossy brick textures (CC0)", "Poly Haven (polyhaven.com)", "Ardenfall and Mirewatch: ground and surfaces"],
  ["Ghoul (CC BY 4.0)", "DJMaesen (sketchfab.com/bumstrum)", "Mirewatch: the Ghouls of the fen"],
  ["Plague Doctor - Bone Mask & Warding Cane (CC BY 4.0)", "Pigcraft (sketchfab.com/s8819296)", "Mirewatch: Mother Quill the healer"],
  ["Animated Stylized Character - Rogue Warrior (CC BY 4.0)", "Karthiknaidu97 (sketchfab.com/Karthiknaidu97)", "Cinderline: the squad hero"],
  ["Zombie Hazmat (CC BY 4.0)", "LxNazarov (sketchfab.com/LxNazarov)", "Cinderline: the ash raiders"],
  ["Low-poly orc (CC BY 4.0)", "Riltariki (sketchfab.com/Riltariki)", "Cinderline: the brutes"],
  ["Orc Warrior (CC BY 4.0)", "Sam.Hendy (sketchfab.com/Sam.Hendy)", "Cinderline: the Ash Warden boss"],
  ["Sorceress (CC BY 4.0)", "AlienKat (sketchfab.com/alienkatgames)", "Spellwright: the witch you play"],
  ["kettle_samurai (CC BY 4.0)", "Zluh (sketchfab.com/grawehill)", "Spellwright: rival duelists and the Warlock"],
  ["Terror Engine - Decayed (CC BY 4.0)", "JuanCarlosOsanteHernandez (sketchfab.com/juancarlososantehernandez)", "Spellwright: imps, shades and brutes"],
  ["Animated Astronaut Character in Space Suit Loop (CC BY 4.0)", "LasquetiSpice (sketchfab.com/LasquetiSpice)", "Threefold: the three heroes and their foes"],
  ["Human Male Assassin Animated (CC BY 4.0)", "bugra.work (sketchfab.com/bugra.work)", "Shadow of Valoria: the hero and hooded townsfolk"],
  ["Knight with Cape, auto-rigged (CC BY 4.0)", "hi3dcc (sketchfab.com/hi3dcc)", "Shadow of Valoria: guards, officials and the Praetorians"],
  ["Wooden Boxes (CC BY 4.0)", "MaX3Dd (sketchfab.com/MaX3Dd)", "Skyguard: street crates"],
  ["Japan Vending Machine (CC BY 4.0)", "ditovirnantio (sketchfab.com/ditovirnantio)", "Cinderline: cover props"],
  ["Low Poly Forest Tree Pack (CC BY 4.0)", "99.Miles (sketchfab.com/99.Miles)", "Spellwright: the forests"],
  ["Pine Trees Pack PS1 Low Poly (CC BY 4.0)", "Vova Truestory (sketchfab.com/VovaTruestory)", "Threefold: the pine forest"],
  ["Low-poly Woman (CC BY 4.0)", "SingleWayArt (sketchfab.com/SingleWayArt)", "Shadow of Valoria: travellers"],
  ["Miner (CC BY 4.0)", "Mateus Schwaab (sketchfab.com/mateusschwaab)", "Shadow of Valoria: duellists"],
  ["Animated Old Man (CC BY 4.0)", "Theo Lerbeil (sketchfab.com/theolerbeil)", "Shadow of Valoria: the doctor informant"],
  ["Peasant Walk (CC BY 4.0)", "Tiarnan Jones (sketchfab.com/tiarnanjones)", "Shadow of Valoria: villagers"],
  ["Simple Low poly Boat (CC BY 4.0)", "Jewel John (sketchfab.com/jeweljohn)", "Ashtide: harbour boats"],
  ["Hot Air Balloon (CC BY 4.0)", "rinkgames (sketchfab.com/rinkgames)", "Ashtide: balloons"],
  ["Stylized Fountain (CC BY 4.0)", "Kesenkai (sketchfab.com/kesenkai)", "Ashtide: plaza fountains"],
  ["Stylized Lantern Post (CC BY 4.0)", "arjunbps (sketchfab.com/arjunbps)", "Ashtide: street lanterns"],
  ["Neutral Peasant (CC BY 4.0)", "ZakRenat (sketchfab.com/strong.lazzy)", "Wrath of Olympus (Unity): citizens"],
  ["Low poly - Spartan Soldier (CC BY 4.0)", "MariosTzavis (sketchfab.com/MariosTzavis)", "Wrath of Olympus (Unity): hoplites, archers and Zeus"],
  ["Cypress Tree - Low Poly (CC BY 4.0)", "Alan Zimmerman (sketchfab.com/nenjo)", "Wrath of Olympus: the forests"],
  ["Ancient Marble Column 3D Asset (CC BY 4.0)", "Mymeria (sketchfab.com/mymeria)", "Wrath of Olympus: ruins"],
  ["Low Poly Classical Column (CC BY 4.0)", "chmonya200 (sketchfab.com/chmonya200)", "Wrath of Olympus: ruins"],
  ["Roman Greco Temple Aged (CC BY 4.0)", "mdsz13 (sketchfab.com/shaz13)", "Wrath of Olympus: the small temples"],
  ["Venus of Milo game asset (CC BY 4.0)", "Alfon L.B (sketchfab.com/alchocospartan)", "Wrath of Olympus: the statues"],
  ["Church of the Holy Apostles (Surp Arakelots), Ani; Bell near Udzo Monastery (CC BY 4.0, adapted)", "Azad Balabanian, Nik (sketchfab.com)", "Bellwake: the abbey and the bell"],
  ["Slope in the forest; Rait Castle; Anchor Church Caves; Carriere Orleans 2; Restormel Castle (CC BY 4.0, adapted)", "archiwum_xyz, Andy's Aerial Archaeology, Shiro Morturn, silvain.yart, 333DDD (sketchfab.com)", "Bellwake: places"],
  ["Cowdray House Ruins; Egglestone Abbey; Callanish; Museum Village Duppel houses (CC BY 4.0, adapted)", "LZCreation, Dok11, megalitharchive, City Museum Berlin (sketchfab.com)", "Bellwake: places"],
  ["Tomb of Elizabeth Norris; Chest Tomb of Edward Burford (CC BY 4.0, adapted)", "Mikhail Volkov (sketchfab.com)", "Bellwake: tombs"],
  ["Swamp Witch; Realistic Elf Warrior From CC; WARRIOR WOMAN; Zombie Walk Test; Viking; Bellmon Priest; Milena; Medieval Peasant Female Outfit; Cursed Undead Soldier Rig (CC BY 4.0, adapted)", "Blue Spirit, Los Bionicos, Oscar Creativo, Wunna Ko Ko, Bunny-HungTD, rickcomics, Red_Ilya, DM-913 (sketchfab.com)", "Bellwake: people"],
  ["Corrupted King; Fallen Paladin; Plague Inquisitor; Armored Executioner; Corrupted Monk; Death Judge; Drowned Hag; Bone Knight; Volcanic Golem (CC BY 4.0, adapted and rigged)", "Pigcraft (sketchfab.com)", "Bellwake: people and creatures"],
  ["Crossbow Lady; Masterfully Realistic Monster; The Wraithskin; Svend; Revna; Medieval poor woman; Balthazar; Pirate Hunter; Gray Wolf (CC BY 4.0, adapted)", "di-luna, 3D Stocks, Brian Trepanier, ChamberSu, carmenpaloma, Jungle Jim, Chenuka Wijesundara, Animal Animator (sketchfab.com)", "Bellwake: people and creatures"],
  ["Plants, rocks, props and skies (CC0); skill icons (CC BY 3.0); IM Fell English and Alegreya Sans (OFL); Kokoro speech model (Apache 2.0)", "Poly Haven; Lorc, Delapouite and others (game-icons.net); Igino Marini, Juan Pablo del Peral; hexgrad", "Bellwake: nature, icons, type and voices"],
  ["Swamp Witch; Sable Knight; Cursed Knight; Maki (Archer) (CC BY 4.0, adapted)", "Blue Spirit (sketchfab.com)", "Shadow of Valoria (new): Sera, the guards, Isolde"],
  ["Ancient Undead Egyptian Warrior (CC BY 4.0, adapted)", "fabip (sketchfab.com)", "Shadow of Valoria (new): the risen"],
  ["Palace, columns, arches, towers and jars (CC BY 4.0, adapted)", "Samuel Francis Johnson / Oneironauticus (sketchfab.com)", "Shadow of Valoria (new): the palace"],
  ["Alhambra pattern I, II and III, Alhambra study II; Muqarnas archway, pillar and wall; Partition panel-5; DOM (CC BY 4.0, adapted)", "orphanrtg; andrea.notarstefano; Mahbobe; saeed khalili (sketchfab.com)", "Shadow of Valoria (new): carved walls and windows"],
  ["Fountain with three putts; Shamshir swords; Moroccan Lantern; Persian Rug; Ottoman table, Pillow and Carpets; Oriental Vase; Wooden Spike Trap; Brazier Bowl; Realistic Palm Tree 4 (CC BY 4.0, adapted)", "3dhdscan, Alexei Zdioruk, Mr.MaroonMoon, GOFOR3D, Nicholas Record, gauvain_boiche, Pikas, Ananda Yokesh, JDegville, Next Spring (sketchfab.com)", "Shadow of Valoria (new): furniture and traps"],
  ["Medieval Wall Torch; Medieval wrought-iron chandelier; Fantasy Fire Pit Brazier; Weathered Medieval Stone Watchtower (CC BY 4.0, adapted); Medieval Iron Lantern (CC0)", "Lais.Marques, BolasMasterOMG, ThE-BeAsT45459, mana5677, Stuffin3D (sketchfab.com)", "Shadow of Valoria (new): lights and towers"],
  ["Medieval Food Stall; Medieval Market Asset Pack; Medieval wooden cart; Wicker Basket; Assorted Old Pots; Ancient Scroll; Wooden Boat; Water Wheel (CC BY 4.0, adapted)", "Mateusz Wolinski, vmatthew, rakutin, Mehdi Shahsavan, Kigha, lpfeffer, MaX3Dd (sketchfab.com)", "Shadow of Valoria (new): the bazaar"],
  ["Medieval Bookshelves; Medieval Book Stack; Gears; Armillary sphere; 6 Medieval Fantasy Study Props; Lion, palais de justice d'Orleans (CC BY 4.0, adapted)", "Jacobic, GetDeadEntertainment, Cecile Amstad, Stellarator, Alexander Patterson, Dystopia (sketchfab.com)", "Shadow of Valoria (new): the library and the cisterns"],
  ["Stone, wood, cloth and skies (CC0); movement: Universal Animation Library (CC0) and Mixamo; Forum and Overlock (OFL); Kokoro speech model (Apache 2.0)", "Poly Haven; Quaternius; Adobe; Denis Masharov, Dario Muhafara; hexgrad", "Shadow of Valoria (new): surfaces, movement, type and voices"],
  ["Snow 02, Searsia Lucida, Namaqualand Boulder 05, Horse Statue 01 and Marble Bust 01; Ice 003 (all CC0)", "Poly Haven (polyhaven.com); ambientCG (ambientcg.com)", "Shadow of Valoria (new): snow, hedges, rocks, statues and ice in The Ice Garden"],
  ["GA Free_251_The Shrewd Scoundrel (CC BY 4.0, given a skeleton)", "Galaxy Abundant (sketchfab.com/galaxyabundant)", "Shadow of Valoria (new): Corin"],
  ["Medieval Peasant Warrior (CC BY 4.0, given a skeleton)", "Azura_SQ (sketchfab.com/Azura_SQ)", "Shadow of Valoria (new): Harl Dorrin and the townsmen"],
  ["Medieval poor woman (CC BY 4.0, clothes changed)", "carmenpaloma (sketchfab.com/carmenpaloma)", "Shadow of Valoria (new): the townswomen"],
  ["Wendigo - Antlered Famine Horror Creature; Photogrammetry - Female colossal head : Junon; Female Hand; Royal Crown (CC BY 4.0, adapted)", "s8819296; davidseve; yanix; incg5764 (sketchfab.com)", "Shadow of Valoria (new): the beast, the face and hands of the Well, the crown"],
  ["Princess Nun Royal Queen (CC BY 4.0, given a skeleton)", "Prozone (sketchfab.com)", "Shadow of Valoria (new): the Regent"],
  ["IVORAE // The Faceless Queen; ORDEVAL // The Gilded Lionheart (CC BY 4.0, adapted)", "the artist named 6 (sketchfab.com)", "Shadow of Valoria (new): golden statues and the Queen's Guard"],
  ["Baroque Chair; Baroque armchair, Palau Moja (Barcelona); Fancy Picture Frame 02 4k; Golden Glow, Antique Three-Arm Candelabrum; Mandarin Scan (CC BY 4.0, adapted)", "Sebastian.Dohnal; Burzon*Comenge; mohamedhussien; mana5677; Franco Pizzani (sketchfab.com)", "Shadow of Valoria (new): the gilded rooms"],
  ["Nine portraits (public domain, Open Access)", "The Metropolitan Museum of Art: a Nuremberg painter, Verspronck, Corneille de Lyon, Ghirlandaio, Dieric Bouts, Courbet, Fra Bartolomeo, Velázquez, Lorenzo di Credi", "Shadow of Valoria (new): the Hall of Husbands"],
  ["Young Medieval Boy [MESHY]; Eyeless Burrower Digging Horror Creature; Steampunk Clockwork Golem Automaton; Steampunk Sentinel (CC BY 4.0, given skeletons)", "Ethan Cox; Pigcraft; Mama (sketchfab.com)", "Shadow of Valoria (new): Tavin, the blind ones, the First Builder and the feeders"],
  ["Steam engine - slide distribution system Rider; Steam Engine; Hiking Shoe 02 (CC BY 4.0, adapted); Boiler from the puffer VIC 32 (CC0)", "3dhdscan; Robert Crosby; Valentin Winkelmann; Scottish Maritime Museum (sketchfab.com)", "Shadow of Valoria (new): the Machine"],
  ["Metal Plate 02, Rusty Metal Grid, Metal Grate Rusty and Rusty Metal 04 (CC0)", "Poly Haven (polyhaven.com)", "Shadow of Valoria (new): iron and copper in the Machine"],
  ["BS-V1 Cyborg; Suzan (CC BY 4.0, adapted)", "Blue Spirit (sketchfab.com)", "Rainhold: Tam and Ilse"],
  ["Balthazar; Sci-Fi Officer; Robot Unit; Your ex-wife's new husband (CC BY 4.0, adapted)", "Jungle Jim (sketchfab.com)", "Rainhold: Bram, the wardens and other characters"],
  ["Steampunk Spider (CC BY 4.0, adapted)", "_surovic_ (sketchfab.com)", "Rainhold: the spider machine"],
  ["Alice; Man In Coat; The Morser 16; Little Rusty Steampunk Robot-assistant (CC BY 4.0, adapted)", "Don Adam, Saitam, anonDutch, Moonlightlll (sketchfab.com)", "Rainhold: characters and machines"],
  ["Futuristic cable car; T200 Dieselpunk Mech; Drone Steampank; Sci-Fi Robotic Hound (CC BY 4.0, adapted)", "Nazareno_rojas, Valentin Winkelmann, verka, zaina (sketchfab.com)", "Rainhold: the cable car and machines"],
  ["Carla Rigged 001; Steampunk Styled Combat Diving Suit; Crab tank WIP; Wooden Boat (CC BY 4.0, adapted)", "Renderpeople, HighPolyDensity, TBONE Creates, donnichols (sketchfab.com)", "Rainhold: characters, the undercity boss and boats"],
  ["HALDREON The Halo of the Forsworn; DURNHELM; KORVADEN The Runebound Axemaster; SOUL HARVESTER The Twin Blades Reaper (CC BY 4.0, adapted and rigged)", "Atahan3D (sketchfab.com)", "Rainhold: the Precentor and his sword, the Lanternkeeper, the Lineman, the Understudy"],
  ["KHAIVOR The Riftbound; Golden Seraph (CC BY 4.0, adapted and rigged)", "Atahan3D; Ognomdrol (sketchfab.com)", "Rainhold: the unremembered, and the Founder"],
  ["Kingslayer Assassin - Dark Fantasy (CC BY 4.0, adapted and rigged)", "Pigcraft (sketchfab.com)", "Rainhold: the monks of the Choir"],
  ["Angel statue (CC BY 4.0, adapted)", "AK STUDIO (sketchfab.com)", "Rainhold: statues in the Choir"],
  ["Mixamo and Quaternius animations; Poly Haven surfaces (CC0); Kokoro speech model (Apache 2.0)", "Adobe, Quaternius, Poly Haven, hexgrad", "Rainhold: movement, surfaces and voices"],
  ["Colt Navy 1851; Winchester 1873 .44 WCF; Stagecoach Shotgun; TNT sticks (CC BY 4.0, simplified)", "iedalton, DarthSid, elijahcobden, Miguel Vega (sketchfab.com)", "Dustwater: guns and dynamite"],
  ["Cowboy - western 01 (CC BY 4.0, adapted and rigged)", "ALTEREGO v.a.c.u.u.m. (sketchfab.com)", "Dustwater: the surveyor and others"],
  ["GA Free_501 Rugged Outlaw Cowboy; GA Free_451 Rugged Cowboy (CC BY 4.0, adapted and rigged)", "Galaxy Abundant (sketchfab.com)", "Dustwater: outlaws and riders"],
  ["Dusty Trail Cowboy; Western Cowboy Rigged; Hunter (CC BY 4.0, adapted and rigged)", "restore50, human being, Ochir.Tostaev (sketchfab.com)", "Dustwater: people of the valley"],
  ["Victorian Woman dress 3d model; Dress of a poor woman; 1830s Frock Coat (CC BY 4.0, adapted and rigged)", "abauerenator, Tijerín Art Studio, Digital Dressmaker (sketchfab.com)", "Dustwater: dresses and coats"],
  ["Oak trees; Realistic fir trees pack; Realistics grass 06 (CC BY 4.0, simplified)", "DJMaesen, LOLIPOP, POLYSCAN (sketchfab.com)", "Dustwater: trees and grass"],
  ["US Mail Stagecoach (CC BY 4.0, adapted)", "tony chopper (sketchfab.com)", "Dustwater: the mail coach"],
  ["Animated Free Bison; Gray Wolf; Farm Cow (CC BY 4.0, simplified and recoloured)", "Anees Animates, Animal Animator, Rukh3D (sketchfab.com)", "Dustwater: animals"],
  ["Realistic Animated Elk, Bear and Donkey (CC BY 4.0, simplified)", "WildMesh 3D (sketchfab.com)", "Dustwater: animals"],
  ["Title Midnight, Rigged and Animated Western Horse (CC BY 4.0, simplified and recoloured)", "Hoodbooger420 (sketchfab.com/Hoodbooger420)", "Dustwater: the horses"],
  ["Microsoft Rocketbox avatars and animations (MIT licence, Copyright (c) 2020 Microsoft)", "Microsoft (github.com/microsoft/Microsoft-Rocketbox)", "Dustwater: townsfolk and their movement"],
  ["Brown Planks 03, Dirt Floor, Brown Mud Dry, Cliff Side textures (CC0)", "Poly Haven (polyhaven.com)", "Dustwater: timber, ground and cliffs"],
  ["Fir, pine, tree, fern, grass and flower scans, rock and prop scans, grass, forest and trail textures (CC0)", "Poly Haven (polyhaven.com)", "Dustwater: plants, rocks, props and country"],
  ["Kokoro speech model (Apache 2.0)", "hexgrad (huggingface.co/hexgrad)", "Dustwater: character voices"],
  ["realistic_possum_3d_model (CC BY 4.0, given bones and movement)", "AidanYT55Twt (sketchfab.com/Pofdpoi)", "Dustwater: the possum"],
  ["Handcar (CC BY 4.0, simplified and textured)", "DmitryO (sketchfab.com/DmitryO)", "Dustwater: the railway handcar"],
  ["Cedarville Cursive typeface (SIL Open Font License 1.1)", "Kimberly Geswein (kimberlygeswein.com)", "Dustwater: the handwritten journal"],
  ["Rye, Ultra, Sancreek and Ewert typefaces", "Google Fonts (via Fontsource)", "Dustwater: painted shop signs"],
  ["Namaqualand Boulder 02 and Boulder 01 (CC0)", "Greg Zaal, Rico Cilliers (polyhaven.com)", "Wrath of Olympus: boulders"],
  ["Modular Fort 01, Modular Wooden Pier, Dutch Ship Medium, Wooden Barrels 01, Wooden Crate 02 (CC0)", "Rico Cilliers, James Ray Cock, Nicolo Zubbini, Jurita Burger (polyhaven.com)", "Wrath of Olympus (Unity): castle, harbour, ships, props"],
  ["Roof 09, Yellow Plaster 02, Roof Planks textures (CC0)", "Rob Tuytel (polyhaven.com)", "Wrath of Olympus (Unity): town houses"],
  ["Unity game engine and the glTFast model loader (MIT licence)", "Unity Technologies", "Wrath of Olympus (Unity): game engine and model loading"],
  ["Ancient Greek Amphora (CC BY 4.0)", "alexi.smnd (sketchfab.com/alexi.smnd)", "Wrath of Olympus: amphorae"],
  ["Shipping containers (CC BY 4.0)", "Mateusz Woli\u0144ski (sketchfab.com/jeandiz)", "Operation Blacksite: container cover"],
  ["Jersey Barrier (CC BY 4.0)", "emran.bayati (sketchfab.com/emran.bayati)", "Operation Blacksite: concrete barriers"],
  ["Drone Animated (CC BY 4.0)", "PolytricityLtd (sketchfab.com/PolytricityLtd)", "Skyguard: the attack drones"],
  ["Zeppelin Aircraft (CC BY 4.0)", "theauditor (sketchfab.com/theauditor)", "Skyguard: the airship"],
  ["Saba V12 '95, low poly (CC BY 4.0)", "DanielZhabotinsky (sketchfab.com/DanielZhabotinsky)", "Skyguard: the getaway car"],
  ["Low Poly Car - De Tomaso P72 2020 (CC BY 4.0)", "roh3d (sketchfab.com/roh3d)", "Cinderline: cars in the plaza"],
  ["Asian Themed Low Poly Night City Buildings (CC BY 4.0)", "99.Miles (sketchfab.com/99.Miles)", "Cinderline: the night city"],
  ["Realistic Sports Car (CC BY 4.0)", "Nez1x75 (sketchfab.com/Nez1x75)", "Midnight Burn: the supercar"],
  ["2008 BMW M3 E92 (CC BY 4.0)", "adrianaflak09 (sketchfab.com/adrianaflak09)", "Midnight Burn: the sport coupe"],
  ["[FREE] Atlanta, Corperate Office Building (CC BY 4.0)", "99.Miles (sketchfab.com/99.Miles)", "Midnight Burn: the glass office tower"],
  ["Victorian Houses (CC BY 4.0)", "meenkatrin (sketchfab.com/meenkatrin)", "Midnight Burn: Victorian townhouses"],
  ["Victorian Building Untextured (CC BY 4.0)", "KaitlinK2000 (sketchfab.com/KaitlinK2000)", "Midnight Burn: brick townhouse"],
  ["Guard Booth with interior (CC BY 4.0)", "castleonsandYT (sketchfab.com/castleonsandYT)", "Midnight Burn: toll booths"],
  ["[FREE] Singapore Office Skyscraper (CC BY 4.0)", "99.Miles (sketchfab.com/99.Miles)", "Midnight Burn: city tower"],
  ["[FREE] London Skyscraper (CC BY 4.0)", "99.Miles (sketchfab.com/99.Miles)", "Midnight Burn: city tower"],
  ["English Cottage Diorama (CC BY 4.0)", "tompauwaert (sketchfab.com/tompauwaert)", "Midnight Burn: countryside cottages"],
  ["Sclater Street Weaver's Houses (CC BY 4.0)", "artfletch (sketchfab.com/artfletch)", "Midnight Burn: London terrace street fronts"],
  ["4 Princelet Street (CC BY 4.0)", "artfletch (sketchfab.com/artfletch)", "Midnight Burn: London townhouse"],
  ["Sclater Street Corner Building (CC BY 4.0)", "artfletch (sketchfab.com/artfletch)", "Midnight Burn: London corner building"],
  ["Platano Tree, London plane (CC BY 4.0, simplified, recoloured)", "gelmi.com.br (sketchfab.com/rodrigogelmi)", "Midnight Burn: London plane trees"],
  ["Realistic HD Red horse chestnut 6/30 (CC BY 4.0, simplified)", "PlantCatalog (sketchfab.com/PlantCatalog)", "Midnight Burn: horse chestnut trees"],
  ["McLaren F1 GTR Longtail AMS2 (CC BY 4.0, text stickers removed, rigged for the game)", "VuckyZ (sketchfab.com/VuckyZ)", "Midnight Burn: car"],
  ["Porsche 911 GT3 (CC BY 4.0)", "ChevroletSS (sketchfab.com/ChevroletSS)", "Midnight Burn: car"],
  ["Victorian Lamp Post #2 (CC BY 4.0)", "overburn401 (sketchfab.com/overburn401)", "Midnight Burn: street lamps"],
  ["2019 Chevrolet Corvette C8 Stingray (CC BY 4.0)", "Hari Prasath R (sketchfab.com/Haris3D)", "Midnight Burn: car"],
  ["2017 Aston Martin DB11 (CC BY 4.0)", "Hari Prasath R (sketchfab.com/Haris3D)", "Midnight Burn: car"],
  ["Lexus RCF GT3 ACC Sprint race car (CC BY 4.0, stickers removed, rigged for the game)", "DRIVER-FIRE (sketchfab.com/DRIVER-FIRE)", "Midnight Burn: car"],
  ["Acura NSX Twin Turbo '91 (CC BY 4.0)", "geevisual55 (sketchfab.com/geevisual55)", "Midnight Burn: car"],
  ["BMW M2 Widebody Drift Car (CC BY 4.0, rigged for the game)", "Drifter Models (sketchfab.com/Golden-Models)", "Midnight Burn: car"],
  ["London map data (ODbL)", "OpenStreetMap contributors (openstreetmap.org/copyright)", "Midnight Burn: real London streets and buildings"],
  ["Upbeat driving tracks: Storm Run, Redline, Neon Overdrive", "Original music made for Tap and Score", "Midnight Burn: music"],
  ["Volvo Polestar One (CC BY 4.0)", "3D Cars Studio (sketchfab.com/3DC_STUDIO)", "Midnight Burn: car"],
  ["Toyota AE86 Sprinter Trueno Zenki (CC BY 4.0)", "Martin Trafas (sketchfab.com/TinoD2)", "Midnight Burn: car"],
  ["2000 Jaguar XJ Sport (CC BY 4.0)", "Fishboe (sketchfab.com/ministephen)", "Midnight Burn: car"],
  ["Realistic Tree, Trees and street props pack, London telephone box, Royal Mail post box, bus stop and bench (CC BY 4.0)", "Sketchfab creators (sketchfab.com), listed on each model page", "Midnight Burn: city trees and street props"],
  ["London street map data (ODbL)", "\u00a9 OpenStreetMap contributors (openstreetmap.org/copyright)", "Midnight Burn: the road layout, River Thames and parks"],
  ["Red Bricks 04, Plastered Wall 05, Concrete Tile Facade and Asphalt 02 textures (CC0)", "Poly Haven (polyhaven.com)", "Midnight Burn: building walls and road"],
  ["Bricks 090, 097, 105, Plaster 001, Tiles 143, Concrete 034, Facade 006, Roofing Tiles 003 and 015A and Grass 004 photo textures (CC0)", "ambientCG (ambientcg.com)", "Midnight Burn: rendered building facades and slate roofs and garden lawns"],
  ["Aerial Grass Rock, Brown Mud 02, Coast Sand Rocks 02 and Dry Ground Rocks textures (CC0)", "Poly Haven (polyhaven.com)", "Wrath of Olympus: terrain"],
  ["Cobblestone Floor 08 and Rocky Terrain 02 and Aerial Mud 1 textures (CC0)", "Poly Haven (polyhaven.com)", "Cinderline: plaza ground"],
  ["Bark Brown 01 and Rock Wall 08 textures (CC0)", "Poly Haven (polyhaven.com)", "Kiko Leap: wood and stone surfaces"],
  ["Brown Mud Leaves 01 texture (CC0)", "Rob Tuytel (polyhaven.com)", "Mirewatch: the fen ground"],
  ["Exalted Beast (CC BY 4.0)", "Spinnee (sketchfab.com/Spinnee)", "Mirewatch: the Reed Stalker"],
  ["Three-headed Beast (CC BY 4.0)", "Chenchanchong (sketchfab.com/Chenchanchong)", "Mirewatch: the Three-Mouthed Hound"],
  ["Ancient Beast Lava (CC BY 4.0)", "Vasian-Digital3D (sketchfab.com)", "Ardenfall: the Emberjaw boss"],
  ["Dark Samurai Shadow Warrior (CC BY 4.0)", "Pigcraft (sketchfab.com/s8819296)", "Olympus: the ronin"],
  ["AURENCAST // The Ivory Oathkeeper (CC BY 4.0)", "Atahan3D", "Skyguard: the guardian you play"],
  ["Ash-Grey Cultist - Ritual Mask & Chains (CC BY 4.0)", "Pigcraft", "Skyguard: the street gang"],
  ["Dark Fantasy Sorceress - Crystal Staff (CC BY 4.0)", "Pigcraft", "Skyguard: the shield sorceress"],
  ["ZUGVEIL // The Final Gambit (CC BY 4.0)", "Atahan3D", "Skyguard: Overload, the final boss"],
  ["Light Fighter Spaceship (Sketchfab Standard licence)", "Kerem Kavalci", "Starbreak: the Ember fighter"],
  ["Futuristic Airfighter CGPT-14 (CC BY 4.0)", "Jungle Jim", "Starbreak: the Lancer fighter"],
  ["SpaceShip (CC BY 4.0)", "JazOone", "Starbreak: the Bulwark gunship"],
  ["Spaceship - CB1 (CC BY 4.0)", "Lezalit", "Starbreak: Dominion raiders"],
  ["Spaceship - Cargo (CC BY 4.0)", "Lezalit", "Starbreak: supply ships"],
  ["Colony Tactical Ship (CC BY 4.0)", "Rakshaan", "Starbreak: the Ark"],
  ["Giant Round Spacestation (CC BY 4.0)", "Jungle Jim", "Starbreak: signal relays"],
  ["Mothership (CC BY 4.0)", "Duane's Mind", "Starbreak: the Dominion cruiser"],
  ["Mothership Platypus (CC BY 4.0)", "Jungle Jim", "Starbreak: the Dominion dreadnought"],
  ["Armored Guard Knight Rig (CC BY 4.0)", "DM-913", "Starbreak: your pilot; Shadow of Valoria: city guards"],
  ["Medieval Knight (sculpture) - game ready (CC BY 4.0)", "by__Rx", "Starbreak: Dominion troopers"],
  ["The Knight (CC BY 4.0)", "Elite Big Speakerman", "Starbreak: blade mercenaries"],
  ["Heavy Knight (CC BY 4.0)", "JakeHoughton", "Starbreak: the Iron Knight"],
  ["Spectral Assassin - Dark Fantasy (CC BY 4.0)", "Pigcraft", "Shadow of Valoria: the hero; Threefold: the Archer"],
  ["MALDRAVEN // The Forsaken Oathkeeper (CC BY 4.0)", "Atahan3D", "Shadow of Valoria: Maldraven; Spellwright: a rival duelist and the crypt brutes; Threefold: the Warden"],
  ["DRAKTHORN // The Violet Outlaw (CC BY 4.0)", "Atahan3D", "Shadow of Valoria: Captain Vane and travellers"],
  ["ALDERIC // The Sovereign King (CC BY 4.0)", "Atahan3D", "Shadow of Valoria: nobles"],
  ["VEXMORTIS // The Plaguebound Alchemist (CC BY 4.0)", "Atahan3D", "Shadow of Valoria: plague doctors"],
  ["CRIMSON PIRATE // The Rain Duelist (CC BY 4.0)", "Atahan.Danaci", "Shadow of Valoria: duelists; Spellwright: rival duelists and broom racers"],
  ["House with a tiled roof (CC BY 4.0)", "Helley", "Shadow of Valoria: town houses"],
  ["Temple USD Workflow Test (CC BY 4.0)", "re1monsen", "Shadow of Valoria: the sanctum"],
  ["DAE Diorama - Forest Loner (CC BY 4.0)", "vervoortward", "Shadow of Valoria: the hollow cabin"],
  ["Rocky path (CC BY 4.0)", "Obi-Wanya", "Shadow of Valoria: rock outcrops"],
  ["Trees Set A (CC BY 4.0)", "Satendra Saraswat", "Shadow of Valoria: trees"],
];
const LICENCE = "https://creativecommons.org/licenses/by/4.0/";
const WORKS = [
  ["Porsche 930 Turbo", "Lionsharp Studios", "Rennsport Turbo"],
  ["Fiat Punto GT", "Lionsharp Studios", "Pocket Rocket"],
  ["BMW M3 E30", "Martin Trafas", "Kestrel"],
  ["Oldsmobile Cutlass", "Barbo", "Brute"],
  ["ZIS-101A Sport 1938", "Comrade1280", "Gilded Roadster"],
  ["Lotus Élise", "Stéphane Agullo", "Stinger"],
  ["1972 Datsun 240k GT (CC BY-SA 4.0)", "Karol Miklas", "Sunrise 240"],
  ["Porsche 911 Carrera 4S (CC BY-SA 4.0)", "Karol Miklas", "Autobahn 4S"],
  ["Bentley Car Model (CC BY 4.0)", "Render_Vendor", "Sovereign GT"],
  ["2004 Cadillac CTS-V race car (CC BY 4.0)", "Dave Love SketchFab", "Warhawk V"],
  ["Hyundai N74 (N Vision 74) (CC BY 4.0)", "MojoLeeDa", "Ember 74"],
  ["Race Car 01 (CC BY 4.0)", "toddeppe", "Ghost GT"],
  ["BMW M2 Widebody Drift Car (CC BY 4.0)", "Drifter Models", "Kaiser Drift"],
  ["Mazda Furai Race Car (CC BY 4.0)", "DRIVER-FIRE", "Furai X"],
  ["2024 Porsche 992 GT3 R (CC BY 4.0)", "Dave Love SketchFab", "Apex GT3-R"],
  ["Lotus Renault F1 Car (CC BY 4.0)", "Kanedog", "Formula L1"],
  ["NEW F1 CAR 2026 (CC BY 4.0)", "Abu Saif", "Formula 26"],
  ["\"130\" (coupe)", "mononofu", "Zephyr Z"],
  ["Phoenix 455", "Daniel Zhabotinsky", "Phoenix 455"],
  ["Mercedes 300SL", "Lexyc16", "Gullwing 300"],
  ["Police car", "SpatialNeglect", "Patrol Cruiser"],
  ["BMW M4 F82", "Black Snow", "Razor RX"],
  ["Nissan GT-R R35", "Black Snow", "Meteor R"],
  ["Porsche 911 GT3 RS", "Black Snow", "Vesper RS"],
  ["Phoenix 455 Interceptor", "Daniel Zhabotinsky", "Phantom Interceptor, police units"],
  ["Cyberpunk car", "4d_Bob", "Specter X"],
  ["Fairheaven Cop Cruiser", "Daniel Zhabotinsky", "police units"],
  ["Generic car pack", "Comrade1280", "traffic cars"],
  ["Civil service vehicles pack", "Comrade1280", "taxi, bus and service vehicles in traffic"],
  ["Cyberpunk City (buildings)", "mortalityrexotable", "skyscrapers in the city"],
  ["Building", "mortalityrexotable", "city buildings"],
  ["City (buildings)", "abhayexe", "city buildings"],
  ["City for my game", "abhayexe", "city buildings"],
  ["New York City", "golukumar", "city buildings"],
  ["Low poly street lamps collection", "woulfric", "street lamps"],
  ["Abribus bus stop bus station", "Configcars / maxipub", "bus stops"],
  ["Standard bus stop", "Pukka Films", "bus stops"],
  ["Classic park bench", "solivoi228", "benches"],
  ["Street decor pack", "Kira", "benches"],
  ["Street hydrant", "yafrankk777", "fire hydrants"],
  ["Conjunto señales de tráfico", "danielrodriguezcarmona", "road signs"],
  ["Dirt road through the forest", "99.Miles", "pine forests over the hills"],
  ["Sakura tree 01", "Jogoss", "cherry trees"],
  ["A fantasy tree", "michael_grodkowski", "trees"],
  ["Japanese maple tree", "OliverMatheGames", "trees"],
  ["Oak tree", "massive-graphisme", "trees"],
  ["Tree 2", "Daniyal Malik", "trees"],
  ["Realistic tree models for games", "fadiyasotodeh", "trees"],
  ["Tree 1 (jasmine and mango)", "farhad.Guli", "trees"],
  ["Tree GN", "TechArtBGN", "trees"],
  ["Maple trees", "Jagobo", "red maple trees"],
  ["Trees set A", "Satendra Saraswat", "trees"],
  ["Road, Avenue, street (worn asphalt texture)", "ahmagh2e", "road"],
  ["Road HD (worn zebra crossing)", "Raph3D", "road"],
];

const MIDNIGHT_BURN_TRACKS = [
  "world_beats_collection-ghost-ride-tokyo-590972",
  "aurosonmusic-night-drive-trap-beat-582670",
  "music-for-videos-night-drive-90s-synthwave-stargirl-180569",
  "sounovamusic-nova-riders-493148",
  "sub_clair-phonk-612397",
  "the_mountain-phonk-phonk-music-496450",
  "jonasblakewood-in-sport-rock-in-sport-rock-music-552104",
  "solarflex-sport-sport-music-558234",
  "magpiemusic-action-trailer-promo-rock-513687",
  "sub_clair-phonk-hard-instrumental-630140 (event playlist)",
  "berrydeep-action-sport-rock-643431 (event playlist)",
  "vaitsez-racing-car-automotive-music-570131 (event playlist)",
  "lnplusmusic-racing-race-car-610934 (event playlist)"
];

export default function CreditsPage() {
  return (
    <LegalPage
      title="Credits"
      lead={<>The cars in Midnight Burn were modelled by independent 3D artists who chose to share their work. Thank you. They are listed here, as the licence asks.</>}
    >
      <LegalSection id="saltfall" title="Saltfall">
        <p>Rock Face 02 by Dario Barresi, processed by Rico Cilliers, adapted from <a href="https://polyhaven.com/a/rock_face_02">Poly Haven</a> (CC0). Terrain uses <a href="/saltfall/FastNoise-LICENSE.txt">FastNoise Lite (MIT)</a>.</p>
      </LegalSection>
      <LegalSection id="midnight-burn" title="Midnight Burn: London map, assets and soundtrack">
        <h3 className="mt-4 font-semibold">London map and elevation</h3>
        <p>Map data © <a className="st-doclink" href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, via <a className="st-doclink" href="https://download.geofabrik.de/">Geofabrik</a> (9 December 2026). The derived Greater London district database is available under the <a className="st-doclink" href="https://opendatacommons.org/licenses/odbl/1-0/">Open Database Licence 1.0</a>. The <a className="st-doclink" href="/unity-midnightburn/StreamingAssets/MB/London/README.txt">district data download index</a> lists the tiles and documents the format.</p>
        <p>Contains public sector information licensed under the <a className="st-doclink" href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>. Environment Agency National LiDAR Programme © Environment Agency copyright and/or database right. First-return surface and terrain models were converted by <a className="st-doclink" href="https://source.coop/rebalance-earth/ea-dem">Robin Wilson and Rebalance Earth</a>. Tap &amp; Score derived the roof estimates.</p>
        <h3 className="mt-4 font-semibold">Vehicle and surface assets</h3>
        <p><a className="st-doclink" href="https://sketchfab.com/3d-models/bmw-m4-f82-8e87379f40fd40dcac0a751e22c1a188">BMW M4 F82</a> by <a className="st-doclink" href="https://sketchfab.com/BlackSnow02">Black Snow</a>, under <a className="st-doclink" href={LICENCE}>CC BY 4.0</a>. Tap &amp; Score optimized the geometry, rigged the wheels and steering, converted the materials, and resized the textures in Blender.</p>
        <p><a className="st-doclink" href="https://ambientcg.com/view?id=Concrete034">Concrete034</a> by ambientCG, under <a className="st-doclink" href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>.</p>
        <p><a className="st-doclink" href="https://sketchfab.com/3d-models/mercedes-benz-clk-lm-ams2-465e4a48d787429da7cf124edfa24675">Mercedes-Benz CLK LM (AMS2)</a> by <a className="st-doclink" href="https://sketchfab.com/vuckyz123">VückyZ</a>, under <a className="st-doclink" href={LICENCE}>CC BY 4.0</a>. Tap &amp; Score adapted the model and rigged the wheels for Blacklist races.</p>
        <h3 className="mt-4 font-semibold">Soundtrack</h3>
        <ul className="mt-2 list-disc pl-6">
          {MIDNIGHT_BURN_TRACKS.map((track) => <li className="break-words" key={track}>{track}</li>)}
        </ul>
      </LegalSection>
      <LegalSection id="cars" title="3D models: cars and buildings">
        <p>Each model below is used under the <a className="st-doclink" href={LICENCE} target="_blank" rel="noopener noreferrer">Creative Commons Attribution 4.0 licence</a> (CC BY 4.0). We found them on Sketchfab. The names in the right-hand column are the names the cars have inside the game.</p>
        <ul className="mt-4 space-y-3">
          {WORKS.map(([title, author, inGame]) => (
            <li key={title} className="st-band p-4">
              <p className="text-[15px] font-semibold text-[#f4f7fd]">{title}</p>
              <p className="text-[14px] mt-0.5">by {author}</p>
              <p className="text-[13.5px] mt-1 text-[#8d9bb8]">In the game: {inGame}</p>
            </li>
          ))}
        </ul>
      </LegalSection>
      <LegalSection id="soldiers" title="3D models: soldiers in Operation Blacksite">
        <p>The soldiers in Operation Blacksite use the models below, also under CC BY 4.0 and also found on Sketchfab. We resized them, compressed the textures and re-posed them with the game&apos;s own animation. The team names, Nightfall and Sentinel, belong to this game.</p>
        <ul className="mt-4 space-y-3">
          {SOLDIERS.map(([title, author, inGame]) => (
            <li key={title} className="st-band p-4">
              <p className="text-[15px] font-semibold text-[#f4f7fd]">{title}</p>
              <p className="text-[14px] mt-0.5">by {author}</p>
              <p className="text-[13.5px] mt-1 text-[#8d9bb8]">In the game: {inGame}</p>
            </li>
          ))}
        </ul>
      </LegalSection>
      <LegalSection id="guns" title="3D models: guns in Operation Blacksite">
        <p>Every firearm in Operation Blacksite is one of the models below, all under CC BY 4.0 and all found on Sketchfab. We resized them, moved them so they sit properly in a hand, trimmed loose parts, compressed the textures and gave them the game&apos;s own names and stats. The weapon names in the game are our own.</p>
        <ul className="mt-4 space-y-3">
          {GUNS.map(([title, author, inGame]) => (
            <li key={title} className="st-band p-4">
              <p className="text-[15px] font-semibold text-[#f4f7fd]">{title}</p>
              <p className="text-[14px] mt-0.5">by {author}</p>
              <p className="text-[13.5px] mt-1 text-[#8d9bb8]">In the game: {inGame}</p>
            </li>
          ))}
        </ul>
      </LegalSection>
      <LegalSection id="props" title="3D models: crates and containers">
        <p>The crates and cargo containers in the free 3D games are from the model below, under CC BY 4.0, found on Sketchfab. We resized it, split it into single pieces and compressed the textures.</p>
        <ul className="mt-4 space-y-3">
          {PROPS.map(([title, author, inGame]) => (
            <li key={title} className="st-band p-4">
              <p className="text-[15px] font-semibold text-[#f4f7fd]">{title}</p>
              <p className="text-[14px] mt-0.5">by {author}</p>
              <p className="text-[13.5px] mt-1 text-[#8d9bb8]">In the game: {inGame}</p>
            </li>
          ))}
        </ul>
      </LegalSection>
      <LegalSection id="gameart" title="3D models: Starbreak, Skyguard, Spellwright, Threefold and Shadow of Valoria">
        <p>The ships, fighters, characters and buildings in Starbreak, Skyguard, Spellwright, Threefold and Shadow of Valoria are the models below, found on Sketchfab and used under the licence shown next to each. We resized them, simplified the shapes, compressed the textures and posed the characters with the games&apos; own animation. The names in the games are our own.</p>
        <ul className="mt-4 space-y-3">
          {GAME_ART.map(([title, author, inGame]) => (
            <li key={title} className="st-band p-4">
              <p className="text-[15px] font-semibold text-[#f4f7fd]">{title}</p>
              <p className="text-[14px] mt-0.5">by {author}</p>
              <p className="text-[13.5px] mt-1 text-[#8d9bb8]">In the game: {inGame}</p>
            </li>
          ))}
        </ul>
      </LegalSection>
      <LegalSection id="changes" title="What we changed">
        <p>We changed every model to fit the game: we resized it, split the wheels off so they spin and steer, removed brand badges, replaced the number plates with the game&apos;s own, simplified the shapes and compressed the textures so they load fast, and made the paint, rims, lights and glass editable in the Garage. For the street props we stood each one upright, set it to real-world size, simplified it and merged its textures into one picture; the lamp lights glow at night. For the forests we cut the trees, bushes, grass and leaves out of the scene and lay them over the game's hills so they follow the ground. For the buildings, we cut single buildings out of larger city scenes, straightened them, simplified the shapes, merged their textures into one picture and added lit windows for night. None of the artists endorse Tap &amp; Score or Midnight Burn.</p>
      </LegalSection>
      <LegalSection id="sharealike" title="Share-alike models">
        <p>The Sunrise 240 and the Autobahn 4S are adapted from two models by Karol Miklas that are licensed CC BY-SA 4.0. Our adapted versions of those two models are shared under the same licence (https://creativecommons.org/licenses/by-sa/4.0/). The licence covers those two models only, not the rest of the game.</p>
      </LegalSection>
      <LegalSection id="trademarks" title="Real car names">
        <p>The cars in the game have their own names. Any resemblance to a real car comes from the artist&apos;s model. Car makers and their trademarks belong to their owners and are not connected to this game.</p>
      </LegalSection>
    </LegalPage>
  );
}
