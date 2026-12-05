// Upgrade 161: the story of Spellwright. Every level has a short briefing (before) and a line when you win (after).
export const PROLOGUE = [
  "The Ember Spire has trained wizards for nine hundred years. Every lantern on its stairs burns with a flame that was lit on the first day, and no one has ever let one go out.",
  "Last night, three of them did.",
  "You are the newest apprentice. You were not meant to notice what was happening, and that is exactly why you did. Rise through the Duel Club, win the Broom League, and go down into the Crypt. Someone is stealing the Spire's fire.",
];
export const EPILOGUE = [
  "The lanterns on the Spire's stairs are burning again, all of them, and the oldest flame is brighter than it has ever been.",
  "Morvane's plan is finished and Vaelrix's crypt is quiet. The headmaster says nothing, but she leaves your name on the first lantern of the stairs.",
  "The Spire has a new Spellwright. Tomorrow there is a new trial. Dust is waiting in the Tome.",
];
export const STORY = {
  duel: [
    ["Pip Larkin is a first-year, loud and kind. He challenges everyone, because losing is the only way he has ever learned.", "Pip grins from the floor. \"Third lantern, by the library door. It went out while I watched. Nobody believes me.\""],
    ["Nessa Quill runs the library. She noticed a page cut out of the Book of First Fires and wants to see if you are the one who did it.", "Nessa lowers her wand. \"Not you. The page was cut with a left-handed knife. Look at the Captain's hands.\""],
    ["Dorian Flint never loses a spar. He says an apprentice who has to ask questions should first learn to stand up.", "Dorian offers a hand. \"My champion's cup was stolen the night the lamps died. Someone wanted me angry.\""],
    ["The Bellwether Twins finish each other's spells and sentences. They duel as a pair because neither will tell you who ordered them to.", "\"The cloaked man paid us in ember coins,\" says one twin. \"They were still warm,\" says the other."],
    ["Sister Ashgrove guards the west tower, where the first flame was lit. She has not left her post in three nights.", "Ashgrove steps aside. \"Go on. The tower stair is the way to Morvane's rooms. I should have been the one to go.\""],
    ["Captain Redmantle leads the Duel Club and has not lost for six years. She is the left-handed one. She says it is only coincidence.", "Redmantle drops her wand. \"Morvane promised the fire would make the Spire strong. I believed him. Stop him.\""],
    ["Archwizard Morvane is the headmaster's old rival. He holds nine stolen flames, and he is burning them to open the Crypt.", "Morvane falls to one knee, and the stolen flames stream back to the lanterns. \"You do not know what sleeps below,\" he whispers."],
  ],
  broom: [
    ["The valley race is the Spire's oldest tradition. A rider named Wren has been cutting the rings short. You are going to fly it clean and catch her.", "Wren laughs at the finish. \"Fast. Come to the sunset race and we will talk about who gave me the shortcut.\""],
    ["At sunset the rings glow gold. The riders say Morvane's agent watches from the third ridge. Keep your eyes on the rings, not on him.", "A figure on the ridge vanishes in smoke. Wren shrugs. \"Storm race next. He does not like thunder, so that is where he hides.\""],
    ["The night race runs through a thunderstorm. It was never supposed to be flown. Lightning shows the rings for half a second at a time.", "You cross the golden arch with the storm behind you. Far below, one more lantern burns again, and the Crypt door stands open."],
  ],
  crypt: [
    ["Floor one. The stairs smell of cold ash. Imps carry the stolen ember coins in their mouths. Take the crystals, they are Spire fire that has gone to stone.", "The coins crack in your hand and warm the first lantern on the way up."],
    ["Floor two. Shades drift between the pillars, and they remember being apprentices. They do not want to fight. The cold makes them.", "A shade pauses at the stairs, almost thanks you, and fades."],
    ["Floor three. Stone brutes guard the hall of old headmasters. Every portrait has had its eyes scratched out.", "One portrait's eyes are painted back. It is the headmaster's, and she is smiling."],
    ["The bottom. Vaelrix was the Spire's first apprentice, and he has been waiting nine hundred years for the lanterns to go out.", "Vaelrix crumbles into embers that rise through the stone. Far above, every lantern flares at once."],
  ],
};
// What each star means on each level, so you know what to try on a replay.
export const STAR_RULES = {
  duel: (i) => ["Win the duel", "Take less than 45 damage", `Win in under ${i >= 5 ? "1:50" : "1:00"}`],
  broom: () => ["Finish in the top 3", "Finish 1st or 2nd", "Finish 1st and fly through 80% of the rings"],
  crypt: () => ["Clear the floor", "Finish with half your health or more", "Collect at least 6 crystals"],
};
