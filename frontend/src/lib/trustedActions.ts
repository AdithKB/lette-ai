import { SenderRole } from '../types'

export interface TrustedActionsPolicy {
  level: number
  autoRespondToUsers: boolean
  autoRespondToContractors: boolean
  autoSendFollowups: boolean
}

const clampLevel = (level: number): number => Math.max(0, Math.min(3, Math.round(level)))

export function getTrustedActionsPolicy(level: number): TrustedActionsPolicy {
  const clampedLevel = clampLevel(level)
  return {
    level: clampedLevel,
    autoRespondToUsers: clampedLevel >= 1,
    autoRespondToContractors: clampedLevel >= 2,
    autoSendFollowups: clampedLevel >= 3,
  }
}

export function getTrustedActionsLabel(level: number): string {
  const clampedLevel = clampLevel(level)
  if (clampedLevel === 0) return 'Manual Only'
  if (clampedLevel === 1) return 'User Replies Trusted'
  if (clampedLevel === 2) return 'Users + Contractors'
  return 'Full Trusted Actions'
}

export function isUserSenderRole(role: string): boolean {
  return role === SenderRole.TENANT || role === SenderRole.LANDLORD || role === SenderRole.PROSPECT
}

export function defaultResponseApproved(level: number, senderRole: string): boolean {
  const policy = getTrustedActionsPolicy(level)
  if (isUserSenderRole(senderRole)) return policy.autoRespondToUsers
  if (senderRole === SenderRole.CONTRACTOR) return policy.autoRespondToContractors
  return false
}
