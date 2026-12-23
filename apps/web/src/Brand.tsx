export function Brand() {
  return <div className="brand flex items-center gap-2.5">
    <svg width="33" height="33" viewBox="0 0 36 36" fill="none" aria-hidden>
      <path d="M30 23a13 13 0 1 1-17-17" stroke="currentColor" strokeWidth="4" strokeLinecap="round"/>
      <path d="M23 23a7 7 0 1 1-10-10M18 18 30 6M22 6h8v8" stroke="currentColor" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>OpenReach
  </div>
}

// A static illustration. The points carry no research or system data.
export function Signal() {
  return <svg viewBox="0 0 560 430" className="signal" aria-hidden>
    <defs>
      <radialGradient id="halo">
        <stop stopColor="#a5b4fc" stopOpacity=".65"/><stop offset="1" stopColor="#818cf8" stopOpacity="0"/>
      </radialGradient>
      <linearGradient id="sweep" x1="0" x2=".7" y1="0" y2="1">
        <stop stopColor="#a5b4fc" stopOpacity="0"/><stop offset="1" stopColor="#a5b4fc" stopOpacity=".55"/>
      </linearGradient>
      <pattern id="ticks" width="20" height="20" patternUnits="userSpaceOnUse">
        <circle cx="10" cy="10" r="1" fill="#a5b4fc" opacity=".22"/>
      </pattern>
    </defs>
    <path fill="url(#ticks)" d="M0 0h560v430H0z"/>
    <g transform="translate(280 215)">
      <circle r="205" fill="url(#halo)" opacity=".57"/>
      {[46,86,126,166,206].map((r,i) => <circle key={r} r={r} fill="none" stroke="#c7d2fe" opacity={.45-i*.07} strokeDasharray={i===3?"2 5":undefined}/>)}
      <circle r="183" fill="none" stroke="#c7d2fe" strokeWidth="6" opacity=".4" strokeDasharray="1 12"/>
      <path d="M-220 0h440M0-210v420" stroke="#a5b4fc" opacity=".25" strokeDasharray="4 6"/>
      <path d="M0 0l-30-181A183 183 0 0 1 159-91Z" fill="url(#sweep)"/>
      <path d="M0 0 159-91" stroke="#e0e7ff" strokeWidth="2"/>
      {([[0,0,10],[109,-62,7],[-119,-43,5],[-61,61,6],[49,117,4],[77,38,4],[-40,-153,4]] as const).map(([x,y,r]) =>
        <g key={x} transform={'translate('+x+' '+y+')'}>
          <circle r="30" fill="url(#halo)"/><circle r={r+6} stroke="#e0e7ff" fill="none" opacity=".4"/>
          <circle r={r} fill="#fff"/>
        </g>)}
    </g>
  </svg>
}
