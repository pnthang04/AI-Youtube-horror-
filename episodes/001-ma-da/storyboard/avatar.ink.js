// Channel picture: the grandmother, half in the dark, her lamp below. node scripts/render_ink.mjs 001-ma-da en avatar.ink.js 93 12 stills output/ink/avatar 8   (crop the middle square)
import {wash, mist, at} from './ink.js'; import {face, lamp} from './kit.js';
export const look = {color: '#c9cabd', ink: '#07080b'};
export const shots = () => [{at: 0, cam: [[640, 360, 1], [640, 360, 1]], ink: () => { wash('M-60 -60H1340V800H-60Z', .95, {soft: 40}); mist(760, 330, 330, 330, .75); at(628, 318, () => face({hair: 'bun', old: 1, look: [-.1, .05], brow: -.5}), {s: 1.5, sx: -1}); at(806, 668, () => lamp(), {s: 3.4}); }, light: () => ({dark: .5, fog: .05, fogY: 980, lamp: [806, 610, 400, 1], core: 1})}];
