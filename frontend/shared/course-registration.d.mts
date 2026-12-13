export type RegistrationMode = 'online' | 'in_person'
export type RegistrationPayload = { full_name: string; phone: string; course_id: string; session_id: string | null; preferred_mode: RegistrationMode; city: string | null; message: string | null; consent: boolean }
export type RegistrationReceipt = { id: string; status: string }
export function registrationEnabled(value: unknown): boolean
export function normalizePhone(value: unknown): string
export function normalizeRegistration(input: unknown): RegistrationPayload | null
export function sameRegistrationOrigin(origin: string | undefined, host: string | undefined, protocol: string, fetchSite?: string): boolean
export function validRegistrationKey(value: unknown): boolean
export function registrationReceipt(value: unknown): RegistrationReceipt | null
