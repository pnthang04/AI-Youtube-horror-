// YouTube banner (2560x1440; phones and desktop show only the middle strip, x 253-1027, y 254-466 here). node scripts/render_ink.mjs 001-ma-da en banner.ink.js 93 12 stills output/ink/banner 8
import {mist, behind, wash, disc, at} from './ink.js'; import {man, boat, lamp, hairBack, deadFace, locks, line, nightRiver} from './kit.js';
export const look = {color: '#c9cabd', ink: '#07080b'};
export const shots = () => [{at: 0, cam: [[640, 360, 1], [640, 360, 1]], ink: () => { nightRiver(268, {bare: 1}); mist(955, 350, 200, 130, .7);
  at(950, 366, () => { const r = 62; hairBack(r, 90, 1.1); deadFace(r); locks(r, 90, .45, 2); }); for (let i = 0; i < 6; i++) line(955 + 30 * Math.sin(i * 2), 462 + i * 9, 190 - 14 * i, .7, i + 3, 4);
  at(352, 432, () => { at(96, -14, () => man({arm: [-60, -60]})); boat(); at(-128, -26, () => lamp(), {s: 1.25}); }, {s: .5}); },
  light: () => ({dark: .3, fog: .2, fogY: 900, lamp: [281, 405, 230, 1], core: .6}), after: o => { o.save(); o.textAlign = 'center'; o.shadowColor = 'rgba(0,0,0,.95)'; o.shadowBlur = 18; o.lineJoin = 'round'; o.strokeStyle = '#07080b'; o.lineWidth = 8;
    const T = (s, y, px, c, f) => { o.font = f + px + 'px Georgia'; o.strokeText(s, 990, y); o.fillStyle = c; o.fillText(s, 990, y); }; T('INK GHOSTS', 500, 92, '#f4f1e6', 'bold '); T('OF ASIA', 592, 92, '#f0a04a', 'bold '); T('Every village has a rule about the dark.', 650, 31, '#e2dfd2', 'italic '); o.restore(); }}];
