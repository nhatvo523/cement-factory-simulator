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
  C0082: '<circle r="14.174"/><text y="7.086" style="font: 19.222px sans-serif">M</text>',
  X8086: '<path d="M-35.434-21.26H35.429L21.257 21.26H-21.262Z M17.714-21.26L29.98-4.904 M-17.719-21.26L-29.985-4.904"/>',
  X8081: '<path d="M-21.257-21.26H21.262V21.26L0 42.521-21.257 21.26Z"/>'+
    '<path d="M-14.172-14.174H10.633M-3.543-14.174L4.438-8.877" stroke-width=".709"/>'+
    '<path d="M7.285-15.846V-12.498L13.981-14.174Z M2.575-12.123L.723-9.334 7.227-7.025Z" fill="currentColor" stroke="none"/>',
  X8164: '<circle r="21.26"/>'+
    '<path d="M19.102-9.335L-9.961-18.781M19.102 9.336L-9.961 18.782'+
    'M-7.086-12.273C-7.086-7.211-4.383-2.531 0 0S9.789 2.532 14.176 0'+
    'M-7.086 12.274C-7.086 7.211-4.383 2.532 0 0S9.789-2.531 14.176 0" fill="none"/>'+
    '<path d="M-7.087 12.274C-2.700 9.743-.001 5.063-.001 .001S-2.700-9.742-7.087-12.272" fill="none" stroke-width=".709"/>',
  X8075Form2: '<path d="M-14.176-7.442H14.172V6.73H-14.176Z M-14.176-7.442L14.172 6.73" stroke-width=".709"/>'+
    '<circle r="3.543" fill="currentColor" stroke-width=".709"/>',
  X2062: '<path d="M-21.262-21.26H21.258V21.259L0 42.517-21.262 21.259Z"/>',
  X2618: '<path d="M-21.257-21.26H21.262V21.259L0 42.517-21.257 21.259Z"/>'+
    '<path d="M-2.757-12.229C3.235-11.272 10.453-8.233 10.453-5.194S-10.629 5.189-10.629-.002 10.453-.002 10.453 5.189C10.453 9.212-2.191 13.232-7.894 12.431" fill="none" stroke-width=".709"/>'+
    '<path d="M-4.812 14.552L-4.347 11.24-11.211 11.962Z" fill="currentColor" stroke="none"/>',
  X8106: '<path d="M-35.434 21.259V-28.347H35.433V28.345H-35.434V21.259H35.433Z"/>'+
    '<path d="M-21.258 21.259L0-14.175 21.261 21.259M-10.629 21.259L0 3.544 10.629 21.259" fill="none"/>',
  X8044: '<path d="M-21.262-42.519H21.258L28.344-28.347V42.52H-28.348V-28.347Z"/>'+
    '<circle cy="-14.172" r="14.174"/>'+
    '<path d="M-14.176-30.019C-6.106-37.238 6.101-37.238 14.172-30.019" fill="none"/>',
  X8146: '<rect x="-21.26" y="-24.803" width="42.519" height="49.605"/>'+
    '<path d="M-15.353-20.374H-5.904L-10.63-15.593ZM-10.63 3.545H-17.716V-15.593H-3.544V3.545ZM5.905-20.374H15.354L10.631-15.593ZM10.631 3.545H3.545V-15.593H17.717V3.545Z"/>'+
    '<path d="M-14.174 14.174H17.716" stroke-width=".709"/>'+
    '<path d="M-10.827 12.502V15.846L-17.522 14.174Z" fill="currentColor" stroke="none"/>',
  X8060: '<rect x="-42.52" y="-14.172" width="85.039" height="28.348"/>'+
    '<path d="M-28.348 0H14.172" stroke-width="1.417"/>'+
    '<path d="M7.476-3.344V3.348L20.867 0Z" fill="currentColor" stroke="none"/>'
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
    '<path d="M-35.434 0H-21.262 M21.258 0H35.434 M0-35.433V-21.261 M0 21.258V35.434" stroke-width=".709"/>' },
  X8086: { viewBox: [-45, -49, 90, 98], svg: isoSymbolGeometry.X8086+
    '<path d="M0-42.517V-28.345M0 28.35V42.522" stroke-width=".709"/>' },
  X8081: { viewBox: [-49, -38, 98, 103], svg: isoSymbolGeometry.X8081+
    '<path d="M-42.519-14.174H-28.343M28.348-14.174H42.52M0 49.607V63.779" stroke-width=".709"/>' },
  X8164: { viewBox: [-49, -38, 98, 76], svg: isoSymbolGeometry.X8164+
    '<path d="M-42.52 0H-28.344M27.988 .356H42.16" stroke-width=".709"/>' },
  X8075Form2: { viewBox: [-43, -24, 86, 48], svg: isoSymbolGeometry.X8075Form2+
    '<path d="M-35.434 0H-21.262M21.258-.356H35.433" stroke-width=".709"/>' },
  X2062: { viewBox: [-48, -35, 96, 103], svg: isoSymbolGeometry.X2062+
    '<path d="M-42.524-14.174H-28.348M0 49.603V63.779" stroke-width=".709"/>' },
  X2618: { viewBox: [-48, -35, 96, 103], svg: isoSymbolGeometry.X2618+
    '<path d="M-42.519-14.174H-28.343M0 49.603V63.779" stroke-width=".709"/>' },
  X8106: { viewBox: [-61, -55, 122, 110], svg: isoSymbolGeometry.X8106+
    '<path d="M-56.692 0H-42.52M0-49.609V-35.433M0 35.43V49.606" stroke-width=".709"/>' },
  X8044: { viewBox: [-52, -68, 104, 136], svg: isoSymbolGeometry.X8044+
    '<path d="M0-63.781V-49.605M-49.61-21.261H-35.434M35.433-21.261H49.605M0 49.606V63.782" stroke-width=".709"/>' },
  X8146: { viewBox: [-31, -34, 62, 68], svg: isoSymbolGeometry.X8146 },
  3871: { viewBox: [-49, -14, 98, 36], svg:
    '<path d="M-42.521 0H42.522"/><circle cx="-21.259" cy="7.086" r="7.086"/><circle cx="21.26" cy="7.086" r="7.086"/>' },
  X8060: { viewBox: [-50, -40, 100, 80], svg: isoSymbolGeometry.X8060+
    '<path d="M-35.434-21.258V-35.43M35.433 21.262V35.434" stroke-width=".709"/>' }
};

// Catalog numbers rise from the hot bottom (C1) to the exhaust at the top (C4).
const preheaterStages = [
  { id: 'C4', tagGroup: 'cyclone_4', x: -65, y: -111 },
  { id: 'C3', tagGroup: 'cyclone_3', x: 65, y: -33 },
  { id: 'C2', tagGroup: 'cyclone_2', x: -65, y: 45 },
  { id: 'C1', tagGroup: 'cyclone_1', x: 65, y: 123 }
];
const preheaterCycloneScale=.9;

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
  },
  beltWeighFeeder: {
    viewBox: [-43, -34, 106, 66],
    ports: { inlet: [-28.348, -7.09], outlet: [35.43, 0], drive: [28.344, 7.086], loadCell: [0, 21.262] },
    label: [0, 38],
    svg: isoSymbolGeometry[3821]+
      '<path d="M-12 7.086V12H12V7.086M0 12V15" fill="none"/>'+
      '<rect x="-6" y="15" width="12" height="6.262" fill="none"/>'
  },
  verticalRawMill: {
    viewBox: [-45, -49, 90, 98],
    ports: {
      inlet: [0, -21.26], outlet: [0, 21.26], recycle_in: [17.714, -21.26],
      air_in: [-28.348, 0], heat_in: [-31.68, -10], drive: [28.343, 0]
    },
    label: [0, 35],
    svg: isoSymbolGeometry.X8086
  },
  finishMill: {
    viewBox: [-45, -49, 90, 98],
    ports: {
      inlet: [-28.348, 0], outlet: [28.343, 0], air_in: [0, -21.26],
      recycle_in: [10, 21.26], drive: [-12, 21.26]
    },
    label: [0, 35],
    svg: isoSymbolGeometry.X8086
  },
  rotaryBagPacker: {
    viewBox: [-31, -34, 62, 68],
    ports: { inlet: [0, -24.803], outlet: [0, 24.802] },
    svg: isoSymbolGeometry.X8146
  },
  bagLoadingStation: {
    viewBox: [-42, -31, 84, 62],
    ports: { inlet: [-34, 0], outlet: [34, 0], drive: [0, 22] },
    svg: '<rect x="-34" y="-22" width="68" height="44"/>'+
      '<path d="M-20-9H-7L-5-5V9H-22V-5ZM-21-5H-6M2 0H22M16-5L22 0L16 5" fill="none"/>'
  },
  bulkLoadingSpout: {
    viewBox: [-36, -34, 72, 68],
    ports: { inlet: [0, -24], outlet: [0, 24] },
    label: [0, 36],
    svg: '<rect x="-12" y="-24" width="24" height="7"/>'+
      '<path d="M-9-17V9H9V-17 M-9 9L-17 24H17L9 9"/>'+
      '<path d="M-9-10H9M-9-3H9M-9 4H9" stroke-width="1.1"/>'+
      '<path d="M0 11V19" stroke-width="1.1"/><path d="M-2.5 16.5L0 21.5 2.5 16.5Z" fill="currentColor" stroke="none"/>'
  },
  truckScale: {
    viewBox: [-46, -30, 92, 66],
    ports: { inlet: [-11, -20], outlet: [36, 0], loadCell: [0, 25] },
    label: [0, 37],
    svg: '<path d="M-27-16H4Q8-16 8-12V1H-31V-12Q-31-16-27-16Z M-17-16V-20H-5V-16 M8-11H20L27-3V1H8 M-33 1H29"/>'+
      '<circle cx="-20" cy="5.5" r="4.5"/><circle cx="18" cy="5.5" r="4.5"/>'+
      '<rect x="-36" y="10" width="72" height="5"/>'+
      '<path d="M-24 15V20M-28 20H-20M24 15V20M20 20H28M-12 15V17H12V15M0 17V19" fill="none"/>'+
      '<rect x="-6" y="19" width="12" height="6" fill="none"/>'
  },
  rotorSeparator: {
    viewBox: [-49, -38, 98, 103],
    ports: { inlet: [-21.257, -14.174], outlet: [21.262, -14.174], coarse_out: [0, 42.521], drive: [0, -21.26] },
    label: [0, 57],
    svg: isoSymbolGeometry.X8081
  },
  processFan: {
    viewBox: [-49, -38, 98, 76],
    ports: { air_out: [21.26, 0], drive: [0, -21.26], damperIndicator: [0, 21.26] },
    label: [29, 32],
    svg: isoSymbolGeometry.X8164
  },
  damperIndicator: {
    viewBox: [-43, -24, 86, 48],
    ports: { indication: [0, -7.442] },
    svg: isoSymbolGeometry.X8075Form2
  },
  bulkSilo: {
    viewBox: [-48, -35, 96, 103],
    ports: { inlet: [0, -21.26], outlet: [0, 42.517], level: [-21.262, 0] },
    label: [0, 59],
    svg: isoSymbolGeometry.X2062
  },
  cyclonePreheater: {
    viewBox: [-113, -169, 226, 353],
    ports: {
      inlet: [65, -160], outlet: [65, 175], gas_out: [-65, -160],
      // Thermal coupling anchors at the C1 riser foot and C4 gas exit.
      kiln_heat_in: [-65, 165], exhaust_heat_out: [-65, -160]
    },
    label: [0, 182],
    // These are readout locations, never ports or additional assets.
    stages: preheaterStages.map(({id,tagGroup,y})=>({id,tagGroup,readout:[118,y]})),
    svg: '<path d="M-105-141V161M105-141V161" fill="none" stroke-dasharray="3 7" opacity=".42"/>'+
      '<g fill="none" stroke="#9abbc9"><path d="M-65-130.134V-160M-69-152L-65-158-61-152"/></g>'+
      '<g fill="none" stroke="#efb972"><path d="M65 161.2653V175M61 168L65 173 69 168"/></g>'+
      preheaterStages.map(({id,x,y},i)=>{
        // Separate arrows meet at the riser; the neutral branch carries suspended meal.
        const riser=-x;
        const entryY=y-14.174*preheaterCycloneScale;
        const entryX=x-Math.sign(x)*(x>0?21.257:21.262)*preheaterCycloneScale;
        const mealStart=i?preheaterStages[i-1].y+42.517*preheaterCycloneScale:-160;
        const gasStart=i<3?preheaterStages[i+1].y-21.26*preheaterCycloneScale:165;
        const tip=entryX-Math.sign(x)*3;
        const tail=tip-Math.sign(x)*5;
        return '<g fill="none" stroke-width="1.5">'+
          '<path d="M'+riser+' '+mealStart+'V'+entryY+'m-4-6 4 6 4-6" stroke="#efb972"/>'+
          '<path d="M'+riser+' '+gasStart+'V'+entryY+'m-4 6 4-6 4 6" stroke="#9abbc9"/>'+
          '<path d="M'+riser+' '+entryY+'H'+entryX+'M'+tail+' '+(entryY-4)+'L'+tip+' '+entryY+' '+tail+' '+(entryY+4)+'"/>'+
          '<circle cx="'+riser+'" cy="'+entryY+'" r="2" fill="currentColor" stroke="none"/></g>'+
          '<g data-cyclone-stage="'+id+'" transform="translate('+x+' '+y+') scale('+preheaterCycloneScale+')" fill="none">'+isoSymbolGeometry.X2618+'</g>'+
          '<text x="'+(x+Math.sign(x)*31)+'" y="'+(y+5)+'" text-anchor="middle" fill="currentColor" stroke="none" style="font: 600 13px system-ui">'+id+'</text>';
      }).join('')
  },
  precalciner: {
    viewBox: [-61, -55, 122, 110],
    ports: { inlet: [0, -28.347], outlet: [0, 28.345], burnerReadout: [-35.434, 9] },
    label: [0, 45],
    svg: isoSymbolGeometry.X8106
  },
  rotaryKiln: {
    viewBox: [-113, -35, 226, 70],
    ports: {
      inlet: [-102, 0], outlet: [102, 0], exhaust_heat_out: [-76, -19],
      heat_in: [66, -19], drive: [-18, 19], burnerReadout: [66, 19]
    },
    label: [0, 34],
    // Long shell, generic drive band and firing mark. No gearbox or supports are implied.
    svg: '<path d="M-92-19H92Q102-19 102-9V9Q102 19 92 19H-92Q-102 19-102 9V-9Q-102-19-92-19Z"/>'+
      '<path d="M-23-19V19M-13-19V19M54 8L66-10 78 8M60 8L66 0 72 8" fill="none"/>'
  },
  grateCooler: {
    viewBox: [-60, -43, 120, 86],
    ports: { inlet: [-48, 0], outlet: [48, 0], heat_out: [0, -24], grateDrive: [24, 24] },
    label: [0, 39],
    svg: '<path d="M-48-24H48V24H-48Z M-48 6H48 M-36 6V12M-24 6V12M-12 6V12'+
      'M0 6V12M12 6V12M24 6V12M36 6V12"/>'+
      '<path d="M-24-3V-16M-29-11L-24-16-19-11M0-3V-16M-5-11L0-16 5-11'+
      'M24-3V-16M19-11L24-16 29-11" fill="none"/>'
  },
  kilnDraftFan: {
    viewBox: [-49, -38, 98, 76],
    ports: { air_in: [-21.26, 0], air_out: [21.26, 0], drive: [0, -21.26], damperIndicator: [0, 21.26] },
    label: [29, 32],
    svg: isoSymbolGeometry.X8164
  }
};
