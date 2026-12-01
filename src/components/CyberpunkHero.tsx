'use client';

import React, { useEffect, useRef, useState, useCallback } from 'react';

/* ═══ ASSET URLS (exact CDN URLs from prompt) ═══ */
const HERO_FRONT = 'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/658f62c6-fdb2-41b9-aa0f-10837f9e72cb.png';
const HERO_BACK = 'https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260914_123603_5ac5732a-900b-4919-9d9c-3c454194b0a5.png';
const MATERIAL_IMG = 'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/96ef2bcd-ed69-4b7e-ab83-8a18d2129d99.png';
const AVATAR_URLS = [
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/caf08036-c63c-4d0c-9b81-43c5a7a49343.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/599a5a28-c9f1-44f9-b01b-adb8b22e8c12.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/fc804805-b23c-40ba-97b0-9ab2ba3efb5d.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/0cb0c1f0-f84a-47bb-bfa1-43b6c7f1575d.png',
  'https://d2ol7oe51mr4n9.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/64e651b1-a8ba-44e8-8fbe-e85fcd6e5cf0.png',
];

const AVATAR_CONFIGS = [
  { hue: 2, sat: 1.2, iw: '112.3%', il: '-5.84%', it: '-3.65%', bg: '#1e3048' },
  { hue: 0, sat: 0.42, iw: '111.5%', il: '-8.82%', it: '-4.41%', bg: '' },
  { hue: 6, sat: 1.3, iw: '113.1%', il: '-4.35%', it: '-0.72%', bg: '' },
  { hue: 0, sat: 0.2, iw: '108.2%', il: '-6.82%', it: '0.76%', bg: '' },
  { hue: 0, sat: 0.68, iw: '114.8%', il: '-10.71%', it: '-2.14%', bg: '' },
];

const NAV_ITEMS = [
  { label: 'Home', id: 'home' },
  { label: 'Build', id: 'requirements' },
  { label: 'Environment', id: 'environments' },
  { label: 'Simulator', id: 'simulation' },
  { label: 'AI Analysis', id: 'results' },
  { label: 'About', id: 'about' },
];

export default function CyberpunkHero() {
  const stageRef = useRef<HTMLDivElement>(null);
  const stackRef = useRef<HTMLDivElement>(null);
  const backRef = useRef<HTMLImageElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const [menuOpen, setMenuOpen] = useState(false);
  const [activeNav, setActiveNav] = useState(0);
  const [activeAvatar, setActiveAvatar] = useState(0);
  const [playActive, setPlayActive] = useState(false);
  const [awake, setAwake] = useState(false);
  const [toastMsg, setToastMsg] = useState('');
  const [toastVisible, setToastVisible] = useState(false);

  const toastTimer = useRef<NodeJS.Timeout | null>(null);
  const mouseRef = useRef({ x: -9999, y: -9999 });
  const smoothRef = useRef({ x: -9999, y: -9999 });
  const rafRef = useRef<number>(0);

  /* ═══ TOAST HELPER ═══ */
  const say = useCallback((msg: string) => {
    if (toastTimer.current) clearTimeout(toastTimer.current);
    setToastMsg(msg);
    setToastVisible(true);
    toastTimer.current = setTimeout(() => setToastVisible(false), 1700);
  }, []);

  /* ═══ PRELOAD HERO BACK IMAGE ═══ */
  useEffect(() => {
    const pre = new Image();
    pre.src = HERO_BACK;
  }, []);

  /* ═══ LAYOUT SCALING (THREE TIERS FROM SPEC) ═══ */
  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;

    function layout() {
      if (!stage) return;
      const PHONE = window.matchMedia('(max-width:520px) and (orientation:portrait)');
      if (PHONE.matches) {
        stage.classList.remove('is-mobile', 'is-fit');
        stage.classList.add('is-phone', 'nav-compact');
        stage.style.width = '';
        stage.style.height = '';
        stage.style.transform = '';
        stage.style.removeProperty('--hf');
        return;
      }

      stage.classList.remove('is-phone');
      const w = window.innerWidth;
      const h = window.innerHeight;
      const mobile = w / h < 1.05;

      stage.classList.toggle('is-mobile', mobile);
      const bh = mobile ? 1366 : 1024;
      const ideal = Math.round(bh * w / h);
      const lo = mobile ? 560 : 1060;
      const hi = mobile ? 1450 : 2600;
      const bw = Math.max(lo, Math.min(hi, ideal));
      const s = Math.min(w / bw, h / bh);

      const hf = Math.min(79, 79 * (bw - 295) / 965).toFixed(2) + 'px';
      stage.style.setProperty('--hf', hf);

      const isFit = Math.abs(ideal - bw) > 1;
      stage.classList.toggle('is-fit', isFit);

      const compact = mobile || s < 0.52;
      stage.classList.toggle('nav-compact', compact);
      if (!compact && menuOpen) setMenuOpen(false);

      stage.style.width = bw + 'px';
      stage.style.height = bh + 'px';
      stage.style.transform = `translate(-50%,-50%) scale(${s})`;
    }

    layout();
    window.addEventListener('resize', layout, { passive: true });
    return () => window.removeEventListener('resize', layout);
  }, [menuOpen]);

  /* ═══ SPOTLIGHT REVEAL (THE SIGNATURE FEATURE) ═══ */
  useEffect(() => {
    const stack = stackRef.current;
    const back = backRef.current;
    const canvas = canvasRef.current;
    if (!stack || !back || !canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const SPOTLIGHT_R = 185;

    function resizeCanvas() {
      if (!canvas || !stack) return;
      canvas.width = stack.offsetWidth;
      canvas.height = stack.offsetHeight;
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas, { passive: true });

    function onPointerMove(e: PointerEvent) {
      if (!stack) return;
      const r = stack.getBoundingClientRect();
      const sx = stack.offsetWidth / r.width;
      const sy = stack.offsetHeight / r.height;
      mouseRef.current.x = (e.clientX - r.left) * sx;
      mouseRef.current.y = (e.clientY - r.top) * sy;

      if (smoothRef.current.x < -1000) {
        smoothRef.current.x = mouseRef.current.x;
        smoothRef.current.y = mouseRef.current.y;
      }
    }

    function onPointerLeave() {
      mouseRef.current.x = -9999;
      mouseRef.current.y = -9999;
    }

    stack.addEventListener('pointermove', onPointerMove);
    stack.addEventListener('pointerleave', onPointerLeave);

    function render(x: number, y: number) {
      if (!ctx || !canvas || !back) return;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const grad = ctx.createRadialGradient(x, y, 0, x, y, SPOTLIGHT_R);
      grad.addColorStop(0, 'rgba(255,255,255,1)');
      grad.addColorStop(0.62, 'rgba(255,255,255,1)');
      grad.addColorStop(0.8, 'rgba(255,255,255,0.5)');
      grad.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(x, y, SPOTLIGHT_R, 0, Math.PI * 2);
      ctx.fill();

      const url = canvas.toDataURL();
      back.style.maskImage = `url(${url})`;
      back.style.webkitMaskImage = `url(${url})`;
    }

    function loop() {
      smoothRef.current.x += (mouseRef.current.x - smoothRef.current.x) * 0.1;
      smoothRef.current.y += (mouseRef.current.y - smoothRef.current.y) * 0.1;
      render(smoothRef.current.x, smoothRef.current.y);
      rafRef.current = requestAnimationFrame(loop);
    }
    rafRef.current = requestAnimationFrame(loop);

    return () => {
      cancelAnimationFrame(rafRef.current);
      window.removeEventListener('resize', resizeCanvas);
      stack.removeEventListener('pointermove', onPointerMove);
      stack.removeEventListener('pointerleave', onPointerLeave);
    };
  }, []);

  /* ═══ AVATAR SELECTION ═══ */
  const chooseAvatar = useCallback((i: number) => {
    const idx = ((i % 5) + 5) % 5;
    setActiveAvatar(idx);
    say(`Identity ${String(idx + 1).padStart(2, '0')}`);
  }, [say]);

  /* ═══ ESCAPE KEY ═══ */
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === 'Escape' && menuOpen) {
        setMenuOpen(false);
        say('Menu closed');
      }
    }
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [menuOpen, say]);

  const scrollToSection = (id: string, label: string) => {
    if (id === 'hero') {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
    }
    setMenuOpen(false);
    say(label);
  };

  const heroHue = AVATAR_CONFIGS[activeAvatar].hue;
  const heroSat = AVATAR_CONFIGS[activeAvatar].sat;

  return (
    <div className="nv-viewport" style={{ height: '100svh', position: 'relative', overflow: 'hidden' }}>
      {/* Sheen grain overlay */}
      <div className="nv-grain" aria-hidden="true" />

      <div
        ref={stageRef}
        className={`nv-stage ${menuOpen ? 'menu-open' : ''}`}
      >
        {/* ── HEADER ── */}
        <header className="nv-header">
          {/* Brand */}
          <a
            className="nv-brand"
            href="#home"
            aria-label="ROBO"
            onClick={(e) => {
              e.preventDefault();
              scrollToSection('home', 'Home');
            }}
          >
            <span style={{ fontSize: '26px', fontWeight: 900, letterSpacing: '0.08em', color: 'var(--ink)' }}>
              ROBO
            </span>
          </a>

          {/* Hamburger button */}
          <button
            className="nv-menu"
            type="button"
            aria-label="Toggle menu"
            aria-expanded={menuOpen}
            onClick={() => {
              const next = !menuOpen;
              setMenuOpen(next);
              say(next ? 'Menu ready' : 'Menu closed');
            }}
          >
            <span /><span /><span />
          </button>

          {/* Nav pill (desktop) */}
          <nav className="nv-nav" aria-label="Main navigation">
            {NAV_ITEMS.map((item, i) => (
              <a
                key={item.id}
                href={`#${item.id}`}
                className={activeNav === i ? 'active' : ''}
                onClick={(e) => {
                  e.preventDefault();
                  setActiveNav(i);
                  scrollToSection(item.id, item.label);
                }}
              >
                {item.label}
              </a>
            ))}
          </nav>

          {/* Join button */}
          <button
            className="nv-join"
            type="button"
            aria-label="Launch RoboSim"
            onClick={() => scrollToSection('requirements', 'Launch RoboSim')}
          >
            <span className="nv-join-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="23" height="23" stroke="var(--ink)" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="7" r="4" />
                <path d="M4.5 21c.4-5 3.1-7.3 7.5-7.3s7.1 2.3 7.5 7.3" />
              </svg>
            </span>
            <span className="nv-join-label">Launch RoboSim</span>
          </button>
        </header>

        {/* Mobile menu panel */}
        <div className="nv-menu-panel" aria-hidden={!menuOpen}>
          {NAV_ITEMS.map((item, i) => (
            <a
              key={item.id}
              href={`#${item.id}`}
              className={activeNav === i ? 'active' : ''}
              onClick={(e) => {
                e.preventDefault();
                setActiveNav(i);
                scrollToSection(item.id, item.label);
              }}
            >
              {item.label}
            </a>
          ))}
          <button
            className="nv-menu-join"
            type="button"
            aria-label="Launch RoboSim"
            onClick={() => scrollToSection('requirements', 'Launch RoboSim')}
          >
            <span className="nv-join-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="26" height="26" stroke="var(--ink)" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="7" r="4" />
                <path d="M4.5 21c.4-5 3.1-7.3 7.5-7.3s7.1 2.3 7.5 7.3" />
              </svg>
            </span>
            <span className="nv-join-label">Launch RoboSim</span>
          </button>
        </div>

        {/* ── HEADLINE ── */}
        <h1 className="nv-headline" id="home">
          <span className="nv-hl-line">BUILD SMARTER — SIMULATE</span>
          <span className="nv-hl-line nv-hl-line2">
            <svg className="nv-chain" viewBox="0 0 151 48" aria-hidden="true">
              <path d="M27 9c-9.9 0-18 6.7-18 15s8.1 15 18 15h20c9.9 0 18-6.7 18-15S56.9 9 47 9H27zm0 8h20c5.3 0 10 3.2 10 7s-4.7 7-10 7H27c-5.3 0-10-3.2-10-7s4.7-7 10-7z" fill="var(--ink)" />
              <path d="M66 9c-9.9 0-18 6.7-18 15s8.1 15 18 15h20c9.9 0 18-6.7 18-15S95.9 9 86 9H66zm0 8h20c5.3 0 10 3.2 10 7s-4.7 7-10 7H66c-5.3 0-10-3.2-10-7s4.7-7 10-7z" fill="var(--ink)" />
              <path d="M105 9c-9.9 0-18 6.7-18 15s8.1 15 18 15h20c9.9 0 18-6.7 18-15S134.9 9 125 9h-20zm0 8h20c5.3 0 10 3.2 10 7s-4.7 7-10 7h-20c-5.3 0-10-3.2-10-7s4.7-7 10-7z" fill="var(--ink)" />
            </svg>
            <span>BEFORE YOU BUILD</span>
          </span>
        </h1>

        {/* ── FEATURES ── */}
        <div className="nv-features">
          <div className="nv-feature"><b>Budget Optimization</b><span>/01</span></div>
          <div className="nv-feature"><b>ML Analysis</b><span>/02</span></div>
          <div className="nv-feature"><b>Real-Time Simulation</b><span>/03</span></div>
        </div>

        {/* ── CREATOR ── */}
        <div className="nv-creator">
          <span className="nv-verified" aria-hidden="true">
            <svg viewBox="0 0 12 12" width="11" height="11" fill="none" stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
              <path d="M2.2 6.2 4.7 8.5 9.8 3" />
            </svg>
          </span>
          <div className="nv-creator-copy">
            ✓ RoboSim_01
            <div className="nv-series">AI Robotics Platform &middot; 2026</div>
          </div>
        </div>

        {/* ── HERO STACK (SPOTLIGHT REVEAL) ── */}
        <div
          className={`nv-hero ${awake ? 'awake' : ''}`}
          id="hero-android"
          style={{
            '--hero-hue': `${heroHue}deg`,
            '--hero-sat': String(heroSat),
          } as React.CSSProperties}
        >
          <div className="nv-hero-stack" ref={stackRef}>
            <img
              className="nv-hero-front"
              src={HERO_FRONT}
              alt="White and silver female android"
            />
            <img
              className="nv-hero-back"
              src={HERO_BACK}
              ref={backRef}
              aria-hidden="true"
              alt=""
            />
            <canvas
              className="nv-hero-mask-canvas"
              ref={canvasRef}
              aria-hidden="true"
            />
          </div>
        </div>

        {/* ── GHOST TYPOGRAPHY ── */}
        <div className="nv-ghost nv-ghost-one" aria-hidden="true">
          R<i className="nv-o-gap" />BO
        </div>
        <div className="nv-ghost nv-ghost-two" aria-hidden="true">SIM</div>

        {/* ── ROBO-O AVATAR ── */}
        <div className="nv-robo-o" aria-hidden="true">
          <img src={HERO_FRONT} alt="" />
        </div>

        {/* ── GLASS CARD ── */}
        <div className="nv-glass-card">
          <div className="nv-card-top">
            <div className="nv-count">
              <strong>AI-POWERED</strong>
              <small>ROBOT DESIGN</small>
            </div>
            <button
              className="nv-eye"
              type="button"
              aria-label="Toggle preview"
              onClick={() => {
                const next = !awake;
                setAwake(next);
                say(next ? 'Previewing live identity' : 'Preview paused');
              }}
            >
              <svg viewBox="0 0 32 22" width="33" height="23" stroke="var(--ink)" strokeWidth="1.8" fill="none">
                <path d="M1 11s6-10 15-10 15 10 15 10-6 10-15 10S1 11 1 11z" />
                <circle cx="16" cy="11" r="3.5" />
              </svg>
            </button>
          </div>
          <p className="nv-card-copy">
            Design a robot around your budget and requirements.
          </p>
          <div className="nv-card-bottom">
            <button
              className="nv-start-btn"
              type="button"
              onClick={() => scrollToSection('requirements', 'Start building')}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                padding: '9px 18px',
                borderRadius: '24px',
                background: 'var(--ink)',
                color: '#fff',
                fontSize: '15px',
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                boxShadow: '0 4px 14px rgba(6,25,47,0.18)',
                transition: 'all 0.2s ease',
              }}
            >
              <span>Start building</span>
              <span style={{ fontSize: '12px' }}>▶</span>
            </button>
            <button
              className="nv-shuffle"
              type="button"
              aria-label="Shuffle avatar"
              onClick={() => chooseAvatar(activeAvatar + 1)}
            >
              <svg viewBox="0 0 30 30" width="27" height="27" stroke="var(--ink)" strokeWidth="1.5" fill="none" strokeLinecap="round" strokeLinejoin="round">
                <path d="M3 8h18l4-4M3 22h18l4 4M25 4v8M25 18v8" />
              </svg>
            </button>
            <button
              className={`nv-play ${playActive ? 'active' : ''}`}
              type="button"
              aria-label="Activate identity"
              aria-pressed={playActive}
              onClick={() => {
                const next = !playActive;
                setPlayActive(next);
                setAwake(next);
                say(next ? 'Identity activated' : 'Identity paused');
              }}
            >
              <svg viewBox="0 0 24 26" width="24" height="26" fill="white">
                <path d="m3 2 19 12L3 26z" />
              </svg>
            </button>
          </div>
        </div>

        {/* ── MATERIAL PILL ── */}
        <div
          className="nv-material"
          style={{ cursor: 'pointer' }}
          onClick={() => scrollToSection('requirements', 'Intelligent Components')}
        >
          <div className="nv-material-pill">
            <div className="nv-material-thumb">
              <img src={MATERIAL_IMG} alt="Intelligent Components preview" />
            </div>
            <div className="nv-material-copy">
              Intelligent<br />Components
            </div>
            <button
              className="nv-material-next"
              type="button"
              aria-label="Build with Intelligent Components"
              onClick={(e) => {
                e.stopPropagation();
                scrollToSection('requirements', 'Intelligent Components');
              }}
            >
              <svg viewBox="0 0 32 32" width="30" height="30" stroke="var(--ink)" strokeWidth="2.4" fill="none" strokeLinecap="round">
                <path d="M7 8 24 25M12 25h12V13" />
              </svg>
            </button>
          </div>
        </div>

        {/* ── GALLERY ── */}
        <div className="nv-gallery" aria-label="Avatar identities">
          {AVATAR_URLS.map((url, i) => (
            <button
              key={i}
              type="button"
              className={`nv-avatar ${activeAvatar === i ? 'active' : ''}`}
              aria-label={`Identity ${String(i + 1).padStart(2, '0')}`}
              style={{
                '--iw': AVATAR_CONFIGS[i].iw,
                '--il': AVATAR_CONFIGS[i].il,
                '--it': AVATAR_CONFIGS[i].it,
                background: AVATAR_CONFIGS[i].bg || undefined,
              } as React.CSSProperties}
              onClick={() => chooseAvatar(i)}
            >
              <img src={url} alt={`Avatar ${i + 1}`} />
            </button>
          ))}
        </div>

        {/* ── SOCIALS ── */}
        <div className="nv-socials">
          <button
            className="nv-social"
            type="button"
            aria-label="Instagram"
            onClick={() => say('Instagram selected')}
          >
            <svg viewBox="0 0 24 24" width="24" height="24" fill="var(--ink)">
              <path d="M7.8 2h8.4A5.8 5.8 0 0 1 22 7.8v8.4a5.8 5.8 0 0 1-5.8 5.8H7.8A5.8 5.8 0 0 1 2 16.2V7.8A5.8 5.8 0 0 1 7.8 2Zm0 2A3.8 3.8 0 0 0 4 7.8v8.4A3.8 3.8 0 0 0 7.8 20h8.4a3.8 3.8 0 0 0 3.8-3.8V7.8A3.8 3.8 0 0 0 16.2 4H7.8Zm4.2 3.2A4.8 4.8 0 1 1 12 16.8a4.8 4.8 0 0 1 0-9.6Zm0 2A2.8 2.8 0 1 0 12 14.8a2.8 2.8 0 0 0 0-5.6Zm5-2.4a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4Z" />
            </svg>
          </button>
          <button
            className="nv-social"
            type="button"
            aria-label="Facebook"
            onClick={() => say('Facebook selected')}
          >
            <svg viewBox="0 0 24 24" width="24" height="24" fill="var(--ink)">
              <path d="M14 8h3V4h-3.5C9.9 4 8 6.2 8 9.5V12H5v4h3v6h4v-6h3.3l.7-4h-4V9.7c0-1.1.5-1.7 2-1.7Z" />
            </svg>
          </button>
          <button
            className="nv-social"
            type="button"
            aria-label="Telegram"
            onClick={() => say('Telegram selected')}
          >
            <svg viewBox="0 0 24 24" width="24" height="24" fill="var(--ink)">
              <path d="M21.7 3.4 2.9 10.7c-1.3.5-1.3 1.2-.2 1.6l4.8 1.5 1.9 5.8c.2.7.1 1 .8 1 .5 0 .8-.2 1.1-.5l2.7-2.6 5.6 4.1c1 .5 1.7.2 2-.9l3.5-16.3c.4-1.4-.5-2-1.4-1.6ZM8.3 13.4l10.5-6.6c.5-.3.9-.1.5.2l-8.5 7.7-.3 3.3-2.2-4.6Z" />
            </svg>
          </button>
        </div>

        {/* ── BOTTOM TAGLINE / TICKER ── */}
        <div className="nv-ticker" aria-label="Tagline" style={{ position: 'absolute', bottom: '14px', left: '50%', transform: 'translateX(-50%)', fontSize: '11px', letterSpacing: '0.25em', fontFamily: 'monospace', fontWeight: 'bold', textTransform: 'uppercase', color: 'var(--muted)', pointerEvents: 'none', userSelect: 'none', whiteSpace: 'nowrap', zIndex: 15 }}>
          DESIGN. BUILD. SIMULATE. ANALYZE.
        </div>

        {/* ── TOAST ── */}
        <div className={`nv-toast ${toastVisible ? 'show' : ''}`} role="status" aria-live="polite">
          {toastMsg}
        </div>
      </div>
    </div>
  );
}
