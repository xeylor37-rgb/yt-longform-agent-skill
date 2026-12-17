// SEX DIARY character library — machine-readable cast. Single source of truth for the rig (chibi_rig.js).
// Design authority: the approved sheet assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png.
// Hex values: measured from the sheet where a clean sample was possible (marked m), otherwise matched by eye (e).
// Every character is an adult, fully clothed, reusable educational storytelling character — not a portrait of a real person.

export const INK = '#1B1512';        // outline, hair-dark, hands and limbs (e)
export const SKIN = '#F8E4CD';       // stylised neutral cream used for every face in the sheet (m #FADABD–#FCE3C6, lifted)
export const HAIR = '#16100C';       // near-black hair (e)
export const GOLD = '#D6971B';       // crown / bands / jewellery (m)
export const BINDI = '#C8161D';      // bindi, tilak (e)

// Palette families from the sheet's "Costume & Color Guide" swatches (all measured, m).
export const FAMILIES = {
  scholar:     { label: 'Scholar / Sage',   names: 'white, ochre, brown',     swatch: ['#FBB311', '#CD6B03'], extra: ['#F3EEE2', '#7A4D3C'] },
  royal:       { label: 'Royal / Elite',    names: 'maroon, purple, gold',    swatch: ['#AF590D', '#751027'], extra: ['#590211', '#4B2A63', GOLD] },
  queen:       { label: 'Female — Queen',   names: 'red, gold, cream',        swatch: ['#B55805', '#DD1D07'], extra: ['#C00E1F', GOLD, '#F3E7CF'] },
  courtesan:   { label: 'Courtesan / Arts', names: 'purple, blue, crimson',   swatch: ['#831D3C', '#8A346C'], extra: ['#5E2A6E', '#2E4A8C', '#A3122A'] },
  householder: { label: 'Householder',      names: 'green, beige, saffron',   swatch: ['#664B17', '#748E51'], extra: ['#E7A54A', '#EDE3CC', '#516D38'] },
  guard:       { label: 'General / Guard',  names: 'blue, red, iron',         swatch: ['#A50C0E', '#24405E'], extra: ['#6E737A'] },
};

// garment: drape | robe | royal | sari | dhoti | kurta     hair: bun | long | greybun | turban | cap
// face: beard style + extra marks. colors: main / second / trim / under. prop: default hand prop.
export const CAST = {
  // ---------------- core cast ----------------
  narrator: { name: 'Narrator (Host)', tier: 'core', family: 'scholar', role: 'Channel guide and story narrator. Speaks to camera; introduces and bridges scenes.',
    hair: 'bun', beard: 'goatee', mustache: 'thin', tilak: false, garment: 'drape',
    colors: { main: '#FB6B11', second: '#E0560A', trim: '#B2701C', under: '#5A3426' }, prop: null, accessories: ['gold hair band'],
    defaultExpr: 'explaining', defaultPose: 'explain', forbidden: ['headphones', 'headset', 'earbuds', 'microphone on head'] },
  vatsyayana: { name: 'Vātsyāyana (Scholar)', tier: 'core', family: 'scholar', role: 'Compiler of the Kama Sutra, shown at work. Always tagged "Artistic reconstruction — not a portrait".',
    hair: 'bun', beard: 'longgoatee', mustache: 'full', tilak: 'urdhva', garment: 'robe',
    colors: { main: '#F3EEE2', second: '#E2D8C3', trim: '#B9A37E', under: '#D8CDB5' }, prop: 'stylus', accessories: ['gold hair band', 'palm-leaf manuscript', 'stylus', 'low writing desk'],
    defaultExpr: 'serious', defaultPose: 'write', label: 'ARTISTIC RECONSTRUCTION — NOT A PORTRAIT' },
  king: { name: 'Royal Patron (King)', tier: 'core', family: 'royal', role: 'Represents royal courts and elite culture; patronage, power, status.',
    hair: 'crown', beard: 'goatee', mustache: 'full', tilak: 'urdhva', garment: 'royal',
    colors: { main: '#590211', second: '#4B2A63', trim: GOLD, under: '#B8862B' }, prop: null, accessories: ['gold crown with green and red jewels', 'gold collar necklace', 'red-and-gold belt', 'cape'],
    defaultExpr: 'confident', defaultPose: 'stand_proud' },
  queen: { name: 'Chief Queen', tier: 'core', family: 'queen', role: 'Royal consort; household authority, social life and relationships at court.',
    hair: 'long', beard: null, mustache: null, tilak: 'bindi', garment: 'sari', lips: '#C8202A', blush: true, lashes: true,
    colors: { main: '#C00E1F', second: '#9E0B19', trim: GOLD, under: '#B8862B' }, prop: null, accessories: ['gold headband with teal maang-tikka', 'gold drop earrings', 'gold necklace'],
    defaultExpr: 'neutral', defaultPose: 'idle' },
  courtesan: { name: 'Courtesan (Ganika)', tier: 'core', family: 'courtesan', role: 'Educated courtesan: arts, music, conversation and social culture. Shown with dignity; never sexualised.',
    hair: 'long', hairColor: '#2B1512', flower: '#E8506E', beard: null, mustache: null, tilak: 'bindi', garment: 'sari', lips: '#B5122A', blush: true, lashes: true, eyes: 'half',
    colors: { main: '#5E2A6E', second: '#2E4A8C', trim: '#E39A2A', under: '#A3122A' }, prop: null, accessories: ['pink flower over left ear', 'gold headband with red maang-tikka', 'gold drop earrings', 'necklace'],
    defaultExpr: 'smiling', defaultPose: 'idle' },
  householder: { name: 'Householder (Grihastha)', tier: 'core', family: 'householder', role: 'Married man of the household: marriage, family life and duties.',
    hair: 'bun', beard: null, mustache: 'handlebar', tilak: false, garment: 'dhoti',
    colors: { main: '#EDE3CC', second: '#E7A54A', trim: '#7A4D2A', under: SKIN }, prop: null, accessories: ['gold hair band', 'ochre uttariya over left shoulder', 'brown belt'],
    defaultExpr: 'serious', defaultPose: 'idle' },
  student: { name: 'Student (Disciple)', tier: 'core', family: 'householder', role: 'Young adult learner of love, ethics and society; asks the questions the viewer would ask.',
    hair: 'bun', beard: null, mustache: null, tilak: false, garment: 'drape', young: true,
    colors: { main: '#516D38', second: '#3F5A2A', trim: '#E3B23C', under: '#3B2C1E' }, prop: 'bag', accessories: ['gold hair band', 'brown satchel with scrolls', 'yellow sash'],
    defaultExpr: 'curious', defaultPose: 'listen_stand' },
  // ---------------- supporting cast ----------------
  pandit: { name: 'Scholar (Pandit)', tier: 'support', family: 'scholar', role: 'Senior learned man; commentary, debate, teaching.',
    hair: 'greybun', beard: 'longgrey', mustache: 'grey', tilak: 'dots', garment: 'drape', blush: true,
    colors: { main: '#C8822E', second: '#A4601F', trim: '#7A4A1C', under: '#6B4A2E' }, prop: 'pothi', accessories: ['grey bun with gold band', 'palm-leaf bundle (pothi)'],
    defaultExpr: 'serious', defaultPose: 'read_stand' },
  vaidya: { name: 'Physician (Vaidya)', tier: 'support', family: 'householder', role: 'Healer; used when a script discusses historical medicine — always paired with a "not medical advice" line.',
    hair: 'turban', turban: '#EDA140', beard: null, mustache: null, tilak: 'urdhva', garment: 'drape',
    colors: { main: '#5E7A3A', second: '#4A6430', trim: '#B08A3C', under: '#6B5A3A' }, prop: 'herbs', accessories: ['saffron head-wrap', 'potted herb / mortar'],
    defaultExpr: 'neutral', defaultPose: 'present' },
  jyotishi: { name: 'Astrologer (Jyotishi)', tier: 'support', family: 'guard', role: 'Astrologer/time-keeper; auspicious timing, calendars, beliefs of the period (presented as historical belief).',
    hair: 'cap', cap: '#24405E', beard: null, mustache: null, tilak: 'urdhva', garment: 'drape',
    colors: { main: '#2B3F66', second: '#1F2F4E', trim: GOLD, under: '#3A2A1C' }, prop: 'sphere', accessories: ['navy cap with gold stars', 'small gold ear studs (NOT ear-discs/headphones)', 'armillary sphere'],
    defaultExpr: 'thinking', defaultPose: 'present' },
  sakha: { name: 'Friend (Sakha)', tier: 'support', family: 'householder', role: 'Male friend/companion; light, cheerful counterpoint in social scenes.',
    hair: 'bun', beard: null, mustache: null, tilak: false, garment: 'dhoti', young: true, blush: true,
    colors: { main: '#F1EADB', second: '#D9C9A6', trim: '#2A1D14', under: SKIN }, prop: null, accessories: ['gold hair band', 'dark sash'],
    defaultExpr: 'happy', defaultPose: 'explain' },
  sakhi: { name: 'Female friend (Sakhi)', tier: 'support', family: 'queen', role: 'Female friend/confidante; conversation, advice, social life.',
    hair: 'long', flower: '#F2A6B0', beard: null, mustache: null, tilak: 'bindi', garment: 'sari', lips: '#C8302E', blush: true, lashes: true,
    colors: { main: '#E97E24', second: '#D06A18', trim: '#F2D38A', under: '#C8302E' }, prop: null, accessories: ['pale pink flower', 'gold maang-tikka', 'gold earrings'],
    defaultExpr: 'smiling', defaultPose: 'idle' },
  pati: { name: 'Husband (Pati)', tier: 'support', family: 'householder', role: 'Husband in marriage scenes (paired with Patni).',
    hair: 'bun', beard: null, mustache: 'handlebar', tilak: false, garment: 'kurta',
    colors: { main: '#F3EEE2', second: '#E0D6C2', trim: '#B3242A', under: '#E8E0CC' }, prop: null, accessories: ['gold hair band', 'red-and-white waist sash'],
    defaultExpr: 'serious', defaultPose: 'idle' },
  patni: { name: 'Wife (Patni)', tier: 'support', family: 'queen', role: 'Wife in marriage scenes (paired with Pati).',
    hair: 'long', beard: null, mustache: null, tilak: 'bindi', garment: 'sari', lips: '#C8302E', blush: true, lashes: true,
    colors: { main: '#F75D17', second: '#D84A10', trim: GOLD, under: '#B3242A' }, prop: null, accessories: ['gold headband and maang-tikka', 'gold drop earrings'],
    defaultExpr: 'smiling', defaultPose: 'idle' },
};

export const CORE = ['narrator', 'vatsyayana', 'king', 'queen', 'courtesan', 'householder', 'student'];
export const SUPPORT = ['pandit', 'vaidya', 'jyotishi', 'sakha', 'sakhi', 'pati', 'patni'];
