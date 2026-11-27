import { lazy, Suspense, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { BrowserRouter, Link, Navigate, NavLink, Outlet, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { errorKey, json, restoreSession, saveSession, tokenRole } from './api'
import { PortalContext, usePortal } from './context'
import { translate } from './i18n'
import type { Language } from './i18n'
import type { Session } from './types'
import { ClaimsPage, NewClaimPage } from './Claims'
import { ResultPage } from './Result'
import { ErrorMessage } from './components'
import { CarLine } from './icons'

const Landing = lazy(() => import('./landing/Landing'))
const langKey = 'muayin.language'

function Protected() {
  const { session, signedOut } = usePortal()
  const location = useLocation()
  // after a deliberate sign-out go home; after an expired session ask to sign in again
  return session ? <Outlet /> : signedOut ? <Navigate to="/" replace /> : <Navigate to="/login" replace state={{ from: location.pathname }} />
}

function NavItems({ className }: { className: string }) {
  const { t, session } = usePortal()
  if (!session) return null
  return <nav className={className} aria-label={t('menu')}>
    <NavLink to="/claims" end>{t(session.role === 'insurer' ? 'queueTitle' : 'yourClaims')}</NavLink>
    {session.role === 'customer' && <NavLink to="/claims/new">{t('newClaim')}</NavLink>}
  </nav>
}

function TopBar({ language, setLanguage, signOut }: { language: Language; setLanguage: (l: Language) => void; signOut: () => void }) {
  const { t, session } = usePortal()
  const { pathname } = useLocation()
  const over = pathname === '/'
  const [scrolled, setScrolled] = useState(false)
  useEffect(() => {
    if (!over) return
    const onScroll = () => setScrolled(window.scrollY > window.innerHeight * .6)
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [over])
  return <header className={`topbar${over ? ' over' : ''}${over && scrolled ? ' scrolled' : ''}`}><div className="in">
    <Link className="brand" to="/" aria-label={`${t('brand')} — ${t('tagline')}`}>
      <span className="mark" aria-hidden="true"><span>م</span></span>
      <span><b>{t('brand')}</b><small>{t('tagline')}</small></span>
    </Link>
    {session && !over && <NavItems className="navlinks" />}
    <div className="seg" role="group" aria-label="Language / اللغة">
      <button type="button" lang="en" aria-pressed={language === 'en'} onClick={() => setLanguage('en')}>EN</button>
      <button type="button" lang="ar" aria-pressed={language === 'ar'} onClick={() => setLanguage('ar')}>عربي</button>
    </div>
    {session && <div className="who"><span className="role-chip">{t(session.role)}</span>
      <button type="button" className="linkbtn" onClick={signOut}>{t('logout')}</button></div>}
    {!session && pathname !== '/login' && <Link className="btn scan sm" to="/login">{t('login')}</Link>}
  </div></header>
}

function Login() {
  const { t, session, signIn } = usePortal()
  const location = useLocation()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [username, setUsername] = useState('')
  const [show, setShow] = useState(false)
  const from = (location.state as { from?: string } | null)?.from
  if (session) return <Navigate to={from && from.startsWith('/claims') ? from : '/claims'} replace />
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    setBusy(true); setError('')
    try {
      const result = await json<{ access_token: string; role?: Session['role'] }>('/auth/login', {
        method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ username: String(fields.get('username')), password: String(fields.get('password')) }),
      })
      const role = result.role ?? tokenRole(result.access_token)
      if (role !== 'customer' && role !== 'insurer') { setError('unsupportedRole'); return }
      signIn({ token: result.access_token, role })
    } catch (cause) { setError(errorKey(cause, true)) }
    finally { setBusy(false) }
  }
  return <div className="login">
    <div className="login-art">
      <div className="grid" aria-hidden="true" />
      <div className="car" aria-hidden="true"><CarLine /><div className="sweep" /></div>
      <div style={{ position: 'relative' }}><p className="eyebrow" style={{ color: 'var(--scan)' }}>{t('tagline')}</p>
        <h1 style={{ marginTop: 12 }}>{t('h1a')} <span style={{ color: 'var(--scan)' }}>{t('h1b')}</span></h1>
        <p>{t('loginLead')}</p></div>
    </div>
    <div className="login-form">
      <form onSubmit={submit} aria-busy={busy} className="enter">
        <div><h2>{t('loginTitle')}</h2><p className="muted" style={{ marginTop: 6 }}>{t('loginHelp')}</p></div>
        <ErrorMessage code={error} />
        <fieldset disabled={busy} style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <div><p className="field" style={{ marginBottom: 8 }}>{t('demoAccounts')}</p>
            <div className="demo-pick">
              {(['demo_customer', 'demo_insurer'] as const).map(name => <button type="button" key={name} aria-pressed={username === name}
                onClick={() => { setUsername(name); setError(''); (document.getElementById('password') as HTMLInputElement | null)?.focus() }}>
                <b>{t(name === 'demo_customer' ? 'demoCustomer' : 'demoInsurer')}</b><span dir="ltr">{name}</span></button>)}
            </div>
            <p className="muted" style={{ fontSize: 13, marginTop: 8 }}>{t('demoHint')}</p></div>
          <label className="field">{t('username')}<input name="username" autoComplete="username" required maxLength={100} autoCapitalize="none" spellCheck={false} dir="ltr" value={username} onChange={e => setUsername(e.target.value)} /></label>
          <label className="field">{t('password')}<span className="pw"><input id="password" name="password" type={show ? 'text' : 'password'} autoComplete="current-password" required dir="ltr" />
            <button type="button" onClick={() => setShow(v => !v)} aria-pressed={show}>{t(show ? 'hidePw' : 'showPw')}</button></span></label>
          <button className="btn primary full" type="submit">{busy ? <span className="spinner" aria-hidden="true" /> : null}{t(busy ? 'loading' : 'login')}</button>
        </fieldset>
      </form>
    </div>
  </div>
}

function RouteFocus() {
  const { pathname } = useLocation()
  useEffect(() => {
    if (pathname !== '/') document.getElementById('main')?.focus({ preventScroll: true })
    window.scrollTo(0, 0)
  }, [pathname])
  return null
}

function Shell({ language, setLanguage, notice, signOut }: { language: Language; setLanguage: (l: Language) => void; notice: string; signOut: () => void }) {
  const { t, session } = usePortal()
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const landing = pathname === '/'
  function out() { signOut(); navigate("/", { replace: true }) }
  return <div className={session && !landing ? 'has-tabs' : ''}>
    <RouteFocus /><a className="skip" href="#main">{t('skip')}</a>
    <TopBar language={language} setLanguage={setLanguage} signOut={out} />
    {!landing && (pathname === '/claims' || pathname === '/claims/') && <NavItems className="navlinks tabbar" />}
    <main id="main" tabIndex={-1}>
      {notice && !landing && <div className="page" style={{ paddingBottom: 0 }}><div className="message" role="status">{t(notice)}</div></div>}
      <Routes>
        <Route path="/" element={<Suspense fallback={<div style={{ minHeight: '100svh', background: 'var(--ink)' }} />}><Landing /></Suspense>} />
        <Route path="/login" element={<Login />} />
        <Route element={<Protected />}>
          <Route path="/claims" element={<ClaimsPage key={session?.token} />} />
          <Route path="/claims/new" element={session?.role === 'customer' ? <NewClaimPage /> : <Navigate to="/claims" replace />} />
          <Route path="/claims/:id" element={<ResultPage key={session?.token} />} />
        </Route>
        <Route path="*" element={<div className="page narrow"><div className="card empty"><h1>{t('missing')}</h1><Link className="btn primary" to="/">{t('home')}</Link></div></div>} />
      </Routes>
    </main>
    {!landing && pathname !== '/login' && <footer className="foot">{t('brand')} · {t('tagline')} · {t('footNote')}</footer>}
  </div>
}

export default function App() {
  const [session, setSession] = useState(restoreSession)
  const [language, setLanguage] = useState<Language>(() => {
    const forced = new URLSearchParams(location.search).get('lang')
    if (forced === 'ar' || forced === 'en') return forced
    try { return localStorage.getItem(langKey) === 'ar' ? 'ar' : 'en' } catch { return 'en' }
  })
  const [notice, setNotice] = useState('')
  const [signedOut, setSignedOut] = useState(false)
  const t = (key: string) => translate(language, key)
  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dir = language === 'ar' ? 'rtl' : 'ltr'
    document.title = language === 'ar' ? 'مُعاين · Mu’ayin' : 'Mu’ayin · مُعاين'
    try { localStorage.setItem(langKey, language) } catch { /* optional preference */ }
  }, [language])
  useEffect(() => {
    const expire = () => { setSession(null); setNotice('unauthorized') }
    window.addEventListener('session-expired', expire)
    return () => window.removeEventListener('session-expired', expire)
  }, [])
  function signIn(value: Session) {
    const persisted = saveSession(value)
    setSession(value); setSignedOut(false); setNotice(persisted ? '' : 'sessionStorage')
  }
  function signOut() { saveSession(null); setSession(null); setSignedOut(true); setNotice('') }
  return <PortalContext.Provider value={{ session, language, t, signIn, signedOut }}><BrowserRouter>
    <Shell language={language} setLanguage={setLanguage} notice={notice} signOut={signOut} />
  </BrowserRouter></PortalContext.Provider>
}
