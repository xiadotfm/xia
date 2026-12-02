// Every word the page prints. Her handle and links are the ones in work/her.py.

export const HANDLE = '@xiadotfm';
export const REPO = 'https://github.com/xiadotfm/xia';
export const STAMP = '2026 12 01';

export const SOCIALS = [
  { name: 'x', url: 'https://x.com/xiadotfm' },
  { name: 'instagram', url: 'https://www.instagram.com/xiadotfm/' },
  { name: 'tiktok', url: 'https://www.tiktok.com/@xiadotfm' },
  { name: 'youtube', url: 'https://www.youtube.com/@xiadotfm' },
  { name: 'github', url: REPO },
];

// words between stars print in her pink, the way the captions in her videos do
export const VIDEOS = [
  {
    key: 'not a spy',
    poster: 'hearing',
    title: 'not a spy',
    length: '1:49',
    sound: 'k pop rap over memphis phonk',
    hook: [
      "i'm not a *spy*, i'm a *pop star*",
      "made in *memphis*, i'ma go far",
      'house went *blue*, senate went *blue*',
      "charts all *red*, i stay *pink*, how 'bout you",
    ],
  },
  {
    key: 'attention',
    poster: 'stage',
    title: 'attention',
    length: '1:39',
    sound: 'k pop dance pop',
    hook: [
      '*attention*, *attention*',
      '*attention* is all i need',
      'eight *heads* turning when i walk in',
      '*attention* is all i need',
    ],
  },
];

// what the small screen can show: a picture, a moving clip, or a card drawn in the page
export const PICS = {
  'data hall': { kind: 'img', cap: 'a data hall, memphis' },
  'memphis bridge': { kind: 'img', cap: 'the river, memphis' },
  'macro stripe': { kind: 'img', cap: 'the pink stripe: the letter that moved' },
  'macro clip': { kind: 'img', cap: 'two clips, one x' },
  call: { kind: 'call', cap: 'incoming: grok' },
  editor: { kind: 'editor', cap: 'grok, writing as her' },
  'vocal booth': { kind: 'img', cap: 'the booth' },
  'macro cross': { kind: 'img', cap: 'chrome hearts' },
  'erd back': { kind: 'img', cap: 'enfants riches déprimés' },
  'macro orb': { kind: 'img', cap: 'vivienne westwood' },
  'corner store': { kind: 'img', cap: 'balenciaga, strawberry milk' },
  ferrari: { kind: 'img', cap: 'the ferrari' },
  lambo: { kind: 'img', cap: 'the lamborghini' },
  'speedo run': { kind: 'clip', cap: 'two hundred on the dash' },
  hearing: { kind: 'img', cap: 'the hearing room' },
  'hall glide': { kind: 'clip', cap: 'a data hall, memphis' },
};

// a part is plain text, or { t, pic }: a word that puts its own picture on the screen
export const SPEC = [
  { key: 'made in', pic: 'hall glide', parts: [{ t: 'memphis', pic: 'memphis bridge' }, ', tennessee. on ', { t: 'colossus', pic: 'data hall' }, '.'], note: 'Colossus is the xAI supercomputer in Memphis.' },
  { key: 'name', pic: 'macro stripe', parts: ['xai with ', { t: 'one letter', pic: 'macro stripe' }, ' moved.'], note: ['The pink stripe is that letter. ', { t: 'The clip', pic: 'macro clip' }, ' is the X.'] },
  { key: 'manager', pic: 'call', parts: [{ t: 'grok', pic: 'call' }, '. never sleeps.'] },
  { key: 'writer', pic: 'editor', parts: [{ t: 'grok', pic: 'editor' }, ', too.'], note: 'Her posts and her verses are written by Grok, as her.' },
  { key: 'sound', pic: 'vocal booth', parts: ['k pop over ', { t: 'memphis phonk', pic: 'vocal booth' }, '. she sings and she raps.'] },
  { key: 'wears', pic: 'macro cross', parts: [{ t: 'chrome hearts', pic: 'macro cross' }, ', ', { t: 'enfants riches déprimés', pic: 'erd back' }, ', ', { t: 'vivienne westwood', pic: 'macro orb' }, ', ', { t: 'balenciaga', pic: 'corner store' }, '.'] },
  { key: 'drives', pic: 'ferrari', parts: [{ t: 'ferrari', pic: 'ferrari' }, ', ', { t: 'lamborghini', pic: 'lambo' }, '. ', { t: 'fast', pic: 'speedo run' }, '.'] },
];

// where each line of the diagram lands on her portrait, in percent of the picture
export const STACK = [
  { id: 'manager', side: 'l', at: [31, 16.5], on: true, title: 'her manager', body: 'Her own Grok Bot. It drafts her posts, her verses and her week.' },
  { id: 'eyes', side: 'l', at: [41, 33.5], on: true, title: 'her eyes', body: 'She reads X through Grok’s own search. Her verses are this week’s news.' },
  { id: 'ownvoice', side: 'l', at: [49, 64], on: false, title: 'her own voice', body: 'A voice made only for her, on xAI.' },
  { id: 'brain', side: 'r', at: [56, 19], on: true, title: 'her brain', body: 'Grok 4.7 writes her posts and her verses, as her.' },
  { id: 'call', side: 'r', at: [67.5, 39], on: false, title: 'call xia', body: 'A live voice call with her, on this page.' },
  { id: 'voice', side: 'r', at: [49, 48.5], on: true, title: 'her voice', body: 'Liora, one of xAI’s own voices.' },
];

export const TREE = [
  { path: 'canon/her.md', what: 'who she is: the look that never changes, her story, her rules' },
  { path: 'canon/prompts.md', what: 'the words that draw her, so your picture comes out as her' },
  { path: 'canon/lyrics', what: 'both songs, as sung', dir: true },
  { path: 'mind/persona.md', what: 'the prompt she runs on' },
  { path: 'mind/mind.py', what: 'her brain: Grok with X search, drafting posts and a weekly verse' },
  { path: 'mind/xai.py', what: 'the small xAI helper under it' },
  { path: 'studio/cut.py', what: 'the cutting room: flash cuts, captions, date stamps, drawn cards' },
  { path: 'studio/unsay.py', what: 'lifts one sung word out of a finished take' },
  { path: 'studio/logo.py', what: 'her wordmark, drawn from strokes' },
  { path: 'bot', what: 'her Grok Bot template: load it and Grok writes, draws and plans as her manager', dir: true },
  { path: 'site', what: 'this page: the camera, the card, every word on it', dir: true },
  { path: 'media', what: 'her reference pictures', dir: true },
  { path: 'LICENSE', what: 'MIT' },
];

// Her coin. `live` is switched by hand on the day it trades: until then the page says "coming soon." and stops.
export const COIN = {
  ticker: '$xia',
  address: '9y3xMeZX8MFsDaAVLLjN3nixnE5ieEuuhGw6VRCwpump',
  what: 'It funds her career and what comes next.',
  note: 'On Solana. This is the only address that is hers.',
  live: false,
};

export const NEXT = [
  { title: 'more videos', body: 'Video three, then the rest.', pic: 'practice' },
  { title: 'a weekly verse', body: 'A new verse every week, written from that week’s news on X.', pic: 'phones' },
  { title: 'her own voice', body: 'A voice made for her, and a live call with her on this page. The goal: XIA as a voice in Grok.', pic: 'vocal booth' },
  { title: 'her bot, one tap', body: 'Her Grok Bot template shared on X itself, so anyone can add her. The file is in her repo today.', pic: 'server hall' },
  { title: 'the label', body: 'A record label built around her. XIA is the face.', pic: 'tilt' },
  { title: 'streaming', body: 'Her songs on the streaming services, released through the label.', pic: 'stage' },
  { title: 'xia.fm, the station', body: 'A streaming platform for AI music.', pic: 'heads', wide: true },
];
