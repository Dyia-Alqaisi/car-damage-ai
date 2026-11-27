export type Role = 'customer' | 'insurer'
export type Status = 'submitted' | 'approved' | 'rejected' | 'expert_review'
export interface Session { token: string; role: Role }
export interface Damage { label: string; confidence: number; polygon: [number, number][]; part: string; severity: string }
export interface Photo { photo_id: string; url: string; width: number; height: number; damages: Damage[] }
export interface EstimateLine { part: string; damages: string[]; severity: string; decision: string; cost_low: number | null; cost_high: number | null; needs_expert_confirmation?: boolean }
export interface Claim {
  id: string; status: Status; created_at: string
  car: { car_class: string; make: string; model: string; year: number; accident_date: string }
  photos: Photo[]
  estimate: { lines: EstimateLine[]; total_low: number; total_high: number; currency: string; prices_are_demo: boolean; warnings: string[] }
  review_signals: { code: string; message: string }[]
  model_version: string; pricing_version: string
}
