import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { BrowserRouter, Link, Navigate, NavLink, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { errorKey, json, restoreSession, saveSession, tokenRole } from './api'
import { PortalContext, usePortal } from './context'
import { translate } from './i18n'
import type { Language } from './i18n'
import type { Session } from './types'
import { ClaimsPage, NewClaimPage } from './Claims'
import { ResultPage } from './Result'
import { ErrorMessage } from './components'

function Protected() {
  const { session } = usePortal()
  return session ? <Outlet /> : <Navigate to="/login" replace />
}
function Login() {
  const { t, session, signIn } = usePortal()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  if (session) return <Navigate to="/claims" replace />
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
  return <div className="login-layout"><div className="intro"><div className="eyebrow">{t('brand')}</div><h1>{t('tagline')}</h1><p>{t('loginHelp')}</p></div>
    <form className="panel login-panel" onSubmit={submit} aria-busy={busy}>
      <h2>{t('login')}</h2><ErrorMessage code={error} />
      <fieldset disabled={busy}><label>{t('username')}<input name="username" autoComplete="username" required maxLength={100} autoCapitalize="none" spellCheck={false} /></label>
        <label>{t('password')}<input name="password" type="password" autoComplete="current-password" required /></label>
        <button className="primary full" type="submit">{t(busy ? 'loading' : 'login')}</button></fieldset>
    </form></div>
}
function RouteFocus() {
  const { pathname } = useLocation()
  useEffect(() => {
    document.getElementById('main')?.focus()
    window.scrollTo(0, 0)
  }, [pathname])
  return null
}
export default function App() {
  const [session, setSession] = useState(restoreSession)
  const [language, setLanguage] = useState<Language>(() => {
    try { return sessionStorage.getItem('motor-claims.language') === 'ar' ? 'ar' : 'en' } catch { return 'en' }
  })
  const [notice, setNotice] = useState('')
  const t = (key: string) => translate(language, key)
  useEffect(() => {
    document.documentElement.lang = language
    document.documentElement.dir = language === 'ar' ? 'rtl' : 'ltr'
    document.title = translate(language, 'brand')
    try { sessionStorage.setItem('motor-claims.language', language) } catch { /* optional preference */ }
  }, [language])
  useEffect(() => {
    const expire = () => { setSession(null); setNotice('unauthorized') }
    window.addEventListener('session-expired', expire)
    return () => window.removeEventListener('session-expired', expire)
  }, [])
  function signIn(value: Session) {
    const persisted = saveSession(value)
    setSession(value); setNotice(persisted ? '' : 'sessionStorage')
  }
  function signOut() { saveSession(null); setSession(null); setNotice('') }
  return <PortalContext.Provider value={{ session, language, t, signIn }}><BrowserRouter>
    <RouteFocus /><a className="skip" href="#main">{t('skip')}</a>
    <header className="header"><Link className="brand" to="/claims"><span className="brand-mark" aria-hidden="true">M</span>{t('brand')}</Link>
      <div className="header-actions"><button className="quiet" lang={language === 'en' ? 'ar' : 'en'} onClick={() => setLanguage(language === 'en' ? 'ar' : 'en')}>{t('language')}</button>
        {session && <><span className="role">{t(session.role)}</span><button className="quiet" onClick={signOut}>{t('logout')}</button></>}</div>
    </header>
    {session && <nav className="nav" aria-label={t('claims')}><NavLink to="/claims" end>{t('claims')}</NavLink>{session.role === 'customer' && <NavLink to="/claims/new">{t('newClaim')}</NavLink>}</nav>}
    <main id="main" tabIndex={-1}>{notice && <div className="message" role="status">{t(notice)}</div>}
      <Routes><Route path="/login" element={<Login />} /><Route element={<Protected />}>
        <Route path="/claims" element={<ClaimsPage key={session?.token} />} />
        <Route path="/claims/new" element={session?.role === 'customer' ? <NewClaimPage /> : <Navigate to="/claims" replace />} />
        <Route path="/claims/:id" element={<ResultPage key={session?.token} />} />
      </Route><Route path="/" element={<Navigate to="/claims" replace />} />
        <Route path="*" element={<div className="panel"><h1>{t('missing')}</h1><Link to="/claims">{t('home')}</Link></div>} />
      </Routes>
    </main><footer>{t('brand')} · {t('tagline')}</footer>
  </BrowserRouter></PortalContext.Provider>
}
