/* Core geometry transcribed from BK-2020-04-PID-1 by Steven Baltakatei Sandoval.
 * CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/
 * https://upload.wikimedia.org/wikipedia/commons/f/f4/ISO_10628-2_2012_Symbols.pdf
 * Translated to local origins and rounded to .001 PDF unit. No nonuniform scaling.
 * The source is an independent redraw, not an ISO publication.
 */
const isoSymbolGeometry = {
  X8085: '<path d="M0-21.26H35.429L21.257 21.26H-21.262L-35.434-21.26Z M21.257-21.26V21.26 M-21.262-21.26V21.26"/>',
  3821: '<circle cx="-28.348" r="7.086"/><circle cx="28.344" r="7.086"/><path d="M-28.348-7.09H28.344M-28.348 7.086H28.344"/>',
  2065: '<path d="M-35.433 0H35.434 M-7.086-21.262L0-28.348 7.086-21.262 M-28.343 0L-21.257-7.086 M21.262-7.086L28.348 0"/>'+
    '<path d="M-21.257-7.086L-7.086-21.262 M21.262-7.086L7.086-21.262" stroke-dasharray="2.835 2.835"/>',
  2064: '<path d="M-21.262-21.26V21.26L0 42.522 21.258 21.26V-21.26"/>',
  C0082: '<circle r="14.174"/><text y="7.086" style="font: 19.222px sans-serif">M</text>'
};

/* Reference geometry includes the preferred connection marks shown in the PDF.
 * The proposal uses the body; connection marks are represented as separate route anchors.
 */
const pidIsoReferences = {
  X8085: { viewBox: [-42, -49, 84, 98], svg: isoSymbolGeometry.X8085+
    '<path d="M0-28.346V-42.522M0 28.345V42.517" stroke-width=".709"/>' },
  3821: { viewBox: [-43, -34, 106, 55], svg: isoSymbolGeometry[3821]+
    '<path d="M-28.348-14.176V-28.348M42.519 0H56.691V14.172" stroke-width=".709"/>' },
  2065: { viewBox: [-42, -35, 84, 43], svg: isoSymbolGeometry[2065] },
  2064: { viewBox: [-49, -49, 78, 120], svg: isoSymbolGeometry[2064]+
    '<path d="M0-28.346V-42.518M-28.348-14.174H-42.524M0 49.607V63.779" stroke-width=".709"/>' },
  C0082: { viewBox: [-42, -42, 84, 84], svg: isoSymbolGeometry.C0082+
    '<path d="M-35.434 0H-21.262 M21.258 0H35.434 M0-35.433V-21.261 M0 21.258V35.434" stroke-width=".709"/>' }
};

/* SVG fragments in local coordinates, for review. Styles and live tags belong to the renderer. */
const pidSymbolLibrary = {
  rotorCrusher: {
    viewBox: [-42, -49, 84, 98],
    ports: { inlet: [0, -21.26], outlet: [0, 21.26], drive: [28.343, 0], instrument: [-28.348, 0] },
    label: [0, 34],
    svg: isoSymbolGeometry.X8085
  },
  beltConveyor: {
    viewBox: [-43, -34, 106, 55],
    ports: { inlet: [-28.348, -7.09], outlet: [35.43, 0], drive: [28.344, 7.086], instrument: [0, -7.09] },
    label: [0, 19],
    svg: isoSymbolGeometry[3821]
  },
  stockpile: {
    viewBox: [-42, -35, 84, 43],
    ports: { inlet: [0, -28.348], outlet: [28.348, 0], instrument: [7.086, -21.262] },
    label: [0, 13],
    svg: isoSymbolGeometry[2065]
  },
  bridgeScraper: {
    viewBox: [-100, -61, 200, 115],
    ports: { inlet: [-92, 19], outlet: [92, 19], drive: [75, 40], instrument: [0, -43] },
    label: [0, 50],
    svg: '<path d="M-82-43H82V-28H-82ZM-80-42L-56-28L-32-43L-8-28L16-43L40-28L64-43L80-28'+
      'M-67-28V28M67-28V28M-39 7L0-28L38 7ZM-52 35H-81M52 35H81"/>'+
      '<circle cx="-67" cy="30" r="5"/><circle cx="67" cy="30" r="5"/>'+
      '<path d="M-92 19H-57M57 19H92M62 19H75V40M-56 13H56A6 6 0 0 1 56 25H-56A6 6 0 0 1-56 13Z'+
      'M-38 14V23M-20 14V23M-2 14V23M16 14V23M34 14V23"/>'
  },
  bufferBin: {
    viewBox: [-49, -49, 78, 120],
    ports: { inlet: [0, -21.26], outlet: [0, 42.522], instrument: [-21.262, -14.174] },
    label: [0, 62],
    svg: isoSymbolGeometry[2064]
  },
  electricMotor: {
    viewBox: [-42, -42, 84, 84],
    ports: { drive: [-14.174, 0], instrument: [0, -14.174] },
    label: [0, 30],
    svg: isoSymbolGeometry.C0082
  },
  mechanicalDrive: {
    viewBox: [-66, -26, 132, 52],
    ports: { driveIn: [-60, 0], driveOut: [60, 0] },
    svg: '<path d="M-60 0H60"/>'
  },
  fieldInstrument: {
    viewBox: [-35, -35, 70, 70],
    ports: { left: [-26, 0], right: [26, 0], top: [0, -26], bottom: [0, 26] },
    svg: '<circle r="26"/>'
  },
  explorerIndicator: {
    viewBox: [-35, -35, 70, 70],
    ports: { left: [-26, 0], right: [26, 0], top: [0, -26], bottom: [0, 26] },
    svg: '<rect x="-26" y="-26" width="52" height="52"/><circle r="26"/><path d="M-26 0H26"/>'
  },
  offPage: {
    viewBox: [-74, -28, 148, 56],
    ports: { upstream: [-55, 0], downstream: [68, 0] },
    svg: '<path d="M-68-18H52L68 0 52 18H-68L-55 0Z"/>'
  }
};
