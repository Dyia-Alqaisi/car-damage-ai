import { createContext, useContext } from 'react'
import type { Language } from './i18n'
import type { Session } from './types'
export const PortalContext = createContext<{
  session: Session | null; language: Language; t: (key: string) => string
  signIn: (value: Session) => void; signedOut?: boolean
}>({ session: null, language: 'en', t: key => key, signIn: () => {} })
export const usePortal = () => useContext(PortalContext)
