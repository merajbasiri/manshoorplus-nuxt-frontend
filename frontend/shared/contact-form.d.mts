export type ContactPayload = {full_name:string; email:string|null; phone:string; subject:string; message:string; consent:boolean}
export function normalizeContact(input: unknown): ContactPayload | null
export function contactReceipt(value: unknown): {id:string} | null
