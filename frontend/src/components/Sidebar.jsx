import { useState, useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuth } from '../hooks/useAuth.jsx'
import { useNavigationGuard } from '../hooks/useNavigationGuard.jsx'
import logoMark from '../assets/logo-mark.png'

// Crisp, zero-dependency inline SVG icons — adapts to currentColor across
// light/dark themes and active/hover states on both desktop and mobile.
const SVG_PATHS = {
  home: <path d="M3 10.5L12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z" />,
  'point-of-sale': <><rect x="3" y="4" width="18" height="16" rx="2" /><path d="M7 8h10M7 12h4M7 16h2" /></>,
  'sales-history': <><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6M8 13h8M8 17h5" /></>,
  customers: <><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75" /></>,
  debtors: <><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></>,
  'purchases-ledger': <><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" /><path d="M3.27 6.96L12 12.01l8.73-5.05M12 22.08V12" /></>,
  'purchase-order': <><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" /><rect x="9" y="3" width="6" height="4" rx="1" /><path d="M9 12h6M9 16h4" /></>,
  creditors: <><path d="M3 21h18M3 10h18M5 6l7-3 7 3M4 10v11M20 10v11M8 14v3M12 14v3M16 14v3" /></>,
  invoice: <><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6M9 15l2 2 4-4" /></>,
  quotation: <><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6M8 13h8M8 17h6" /></>,
  'inventory-ledger': <><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /><rect x="8" y="2" width="8" height="4" rx="1" /><path d="M8 12h8M8 16h8" /></>,
  'chart-of-accounts': <><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z" /></>,
  trialbalance: <><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" /><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" /></>,
  'trial-balance': <><path d="M12 3v18M5 8l7-3 7 3M3 14h4l-2-6-2 6zm14 0h4l-2-6-2 6z" /></>,
  'balance-sheet': <><rect x="4" y="2" width="16" height="20" rx="2" /><path d="M8 6h8M8 10h8M8 14h2M14 14h2M8 18h2M14 18h2" /></>,
  vat: <><circle cx="9" cy="9" r="2" /><circle cx="15" cy="15" r="2" /><path d="M16 8L8 16" /><rect x="3" y="3" width="18" height="18" rx="2" /></>,
  'profit-asn-loss': <><path d="M3 3v18h18" /><path d="M18 9l-5 5-4-4-3 3" /></>,
  'financial-samary': <><circle cx="12" cy="12" r="9" /><path d="M14.5 9a2.5 2.5 0 0 0-5 0c0 2 5 2 5 4a2.5 2.5 0 0 1-5 0M12 6v12" /></>,
  moneyflow: <><rect x="2" y="6" width="20" height="12" rx="2" /><circle cx="12" cy="12" r="2" /><path d="M6 12h.01M18 12h.01" /></>,
  debts: <><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" /><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" /></>,
  inventory: <><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" /></>,
  expenses: <><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" /></>,
  'bank-loans': <><path d="M3 21h18M3 10h18M5 6l7-3 7 3M4 10v11M20 10v11" /></>,
  assets: <><rect x="3" y="3" width="18" height="18" rx="2" /><path d="M3 9h18M9 21V9" /></>,
  payrol: <><rect x="2" y="7" width="20" height="14" rx="2" /><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" /></>,
  budgeting: <><circle cx="12" cy="12" r="9" /><circle cx="12" cy="12" r="5" /><circle cx="12" cy="12" r="1.5" /></>,
  'personal-accounting': <><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" /><circle cx="12" cy="7" r="4" /></>,
  deadline: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 3" /></>,
  messages: <><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" /><path d="M22 6l-10 7L2 6" /></>,
  'activity-logs': <><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" /></>,
  settings: <><circle cx="12" cy="12" r="3" /><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" /></>,
}

export function NavIcon({ slug }) {
  return (
    <span className="menu-icon" aria-hidden="true">
      <svg
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        {SVG_PATHS[slug] || <circle cx="12" cy="12" r="4" />}
      </svg>
    </span>
  )
}

// NAV is built from a function so labels re-translate whenever the
// active language changes (t comes from the component, not module scope).
//
// 'community' accounts are Vikoba/social-savings groups, not businesses —
// they never see business-operational items (POS, sales, purchases,
// invoicing, inventory, accounting, reports, payroll). They get their own
// Group Ledger instead (see the community-only item below).
function buildNav(t) {
  return [
    { type: 'item', label: t('nav.home'), icon: 'home', path: '/app' },
    {
      type: 'group', label: t('nav.salesGroup'), key: 'sales', accountTypes: ['business'],
      roles: ['admin', 'manager', 'sales', 'accountant'],
      children: [
        { label: t('nav.pos'), icon: 'point-of-sale', path: '/app/pos' },
        { label: t('nav.salesHistory'), icon: 'sales-history', path: '/app/sales' },
        { label: t('nav.customers'), icon: 'customers', path: '/app/customers' },
        { label: t('nav.invoices'), icon: 'invoice', path: '/app/invoices' },
        { label: t('nav.quotations'), icon: 'quotation', path: '/app/quotations' },
      ],
    },
    {
      type: 'group', label: t('nav.purchasesGroup'), key: 'purchases', accountTypes: ['business'],
      roles: ['admin', 'manager', 'inventory', 'accountant'],
      children: [
        { label: t('nav.purchasesLedger'), icon: 'purchases-ledger', path: '/app/purchases' },
        { label: t('nav.purchaseOrders'), icon: 'purchase-order', path: '/app/purchase-orders' },
        { label: t('nav.suppliers'), icon: 'customers', path: '/app/suppliers' },
      ],
    },
    {
      type: 'group', label: t('nav.debtorsGroup'), key: 'debtors', accountTypes: ['business', 'personal'],
      roles: ['admin', 'manager', 'accountant', 'sales'],
      children: [
        { label: t('nav.clientsDebtors'), icon: 'debtors', path: '/app/debtors' },
        { label: t('nav.debtorsReport'), icon: 'debts', path: '/app/reports/debtors' },
      ],
    },
    {
      type: 'group', label: t('nav.creditorsGroup'), key: 'creditors', accountTypes: ['business', 'personal'],
      roles: ['admin', 'manager', 'accountant', 'inventory'],
      children: [
        { label: t('nav.creditorsReport'), icon: 'creditors', path: '/app/reports/creditors' },
        { label: t('nav.creditorsLedger'), icon: 'creditors', path: '/app/creditors' },
      ],
    },
    {
      type: 'group', label: t('nav.inventoryGroup'), key: 'inventory', accountTypes: ['business'],
      roles: ['admin', 'manager', 'inventory', 'accountant'],
      children: [
        { label: t('nav.inventoryLedger'), icon: 'inventory-ledger', path: '/app/inventory' },
        { label: t('nav.inventoryValuation'), icon: 'inventory', path: '/app/reports/inventory-valuation' },
      ],
    },
    {
      type: 'group', label: t('nav.accountingReportsGroup'), key: 'accounting', accountTypes: ['business'],
      roles: ['admin', 'manager', 'accountant'],
      children: [
        { label: t('nav.chartOfAccounts'), icon: 'chart-of-accounts', path: '/app/accounting/chart-of-accounts' },
        { label: t('nav.generalLedger'), icon: 'trialbalance', path: '/app/accounting/general-ledger' },
        { label: t('nav.bankReconciliation'), icon: 'bank-loans', path: '/app/bank-reconciliation' },
        { label: t('nav.trialBalance'), icon: 'trial-balance', path: '/app/reports/trial-balance' },
        { label: t('nav.balanceSheet'), icon: 'balance-sheet', path: '/app/reports/balance-sheet' },
        { label: t('nav.vatReturn'), icon: 'vat', path: '/app/reports/vat-return' },
        { label: t('nav.profitLoss'), icon: 'profit-asn-loss', path: '/app/reports/profit-loss' },
        { label: t('nav.financialSummary'), icon: 'financial-samary', path: '/app/reports/financial-summary' },
        { label: t('nav.cashFlow'), icon: 'moneyflow', path: '/app/reports/cashflow' },
      ],
    },
    {
      type: 'group', label: t('nav.expensesGroup'), key: 'expenses', accountTypes: ['business', 'personal'],
      roles: ['admin', 'manager', 'accountant'],
      children: [
        { label: t('nav.expensesItem'), icon: 'expenses', path: '/app/expenses' },
      ],
    },
    { type: 'item', label: t('nav.bankLoans'), icon: 'bank-loans', path: '/app/bank-loans', accountTypes: ['business', 'personal'], roles: ['admin', 'manager', 'accountant'] },
    { type: 'item', label: t('nav.assets'), icon: 'assets', path: '/app/assets', accountTypes: ['business', 'personal'], roles: ['admin', 'manager', 'accountant'] },
    { type: 'item', label: t('nav.payroll'), icon: 'payrol', path: '/app/payroll', accountTypes: ['business'], roles: ['admin', 'manager', 'accountant'] },
    { type: 'item', label: t('nav.budgets'), icon: 'budgeting', path: '/app/budgets', accountTypes: ['business', 'personal'], roles: ['admin', 'manager', 'accountant'] },
    { type: 'item', label: t('nav.personal'), icon: 'personal-accounting', path: '/app/personal', accountTypes: ['business', 'personal'] },
    { type: 'item', label: t('nav.messages'), icon: 'messages', path: '/app/messages' },
    { type: 'item', label: t('nav.deadlines'), icon: 'deadline', path: '/app/deadlines' },
    { type: 'item', label: t('nav.activityLogsItem'), icon: 'activity-logs', path: '/app/activity', roles: ['manager', 'admin', 'superadmin'] },
    { type: 'item', label: t('nav.groupLedger'), icon: 'personal-accounting', path: '/app/community/ledger', accountTypes: ['community'] },
    { type: 'item', label: t('nav.settingsItem'), icon: 'settings', path: '/app/settings', roles: ['admin', 'manager'] },
  ]
}

// Every nav icon is now a slug that maps to /public/icons/<slug>.gif —
// see ICON_SRC below for the actual file lookup used at render time.
function iconSrc(slug) {
  return `/icons/${slug}.gif`
}

// Static path -> translation key map, used by App.jsx to resolve page titles
// without needing the fully-built (and thus language-dependent) NAV array.
// Flat list of every leaf nav item (groups expanded), in the same order
// they appear in the sidebar — used by BottomNav so the phone tab bar can
// show every destination the sidebar has, not just a hand-picked subset.
export function buildFlatNav(t) {
  const flat = []
  buildNav(t).forEach((entry) => {
    if (entry.type === 'item') flat.push(entry)
    else entry.children.forEach((child) => flat.push({ ...child, accountTypes: entry.accountTypes, roles: entry.roles }))
  })
  return flat
}

export const PAGE_TITLE_KEYS = {
  '/app': 'nav.home',
  '/app/pos': 'nav.pos',
  '/app/sales': 'nav.salesHistory',
  '/app/customers': 'nav.customers',
  '/app/debtors': 'nav.clientsDebtors',
  '/app/purchases': 'nav.purchasesLedger',
  '/app/purchase-orders': 'nav.purchaseOrders',
  '/app/suppliers': 'nav.suppliers',
  '/app/creditors': 'nav.creditorsLedger',
  '/app/invoices': 'nav.invoices',
  '/app/quotations': 'nav.quotations',
  '/app/inventory': 'nav.inventoryLedger',
  '/app/reports/profit-loss': 'nav.profitLoss',
  '/app/reports/financial-summary': 'nav.financialSummary',
  '/app/reports/cashflow': 'nav.cashFlow',
  '/app/reports/debtors': 'nav.debtorsReport',
  '/app/reports/creditors': 'nav.creditorsReport',
  '/app/reports/inventory-valuation': 'nav.inventoryValuation',
  '/app/reports/trial-balance': 'nav.trialBalance',
  '/app/reports/balance-sheet': 'nav.balanceSheet',
  '/app/reports/vat-return': 'nav.vatReturn',
  '/app/accounting/chart-of-accounts': 'nav.chartOfAccounts',
  '/app/accounting/general-ledger': 'nav.generalLedger',
  '/app/bank-reconciliation': 'nav.bankReconciliation',
  '/app/payroll': 'nav.payroll',
  '/app/budgets': 'nav.budgets',
  '/app/expenses': 'nav.expensesItem',
  '/app/bank-loans': 'nav.bankLoans',
  '/app/assets': 'nav.assets',
  '/app/personal': 'nav.personal',
  '/app/community/ledger': 'nav.groupLedger',
  '/app/deadlines': 'nav.deadlines',
  '/app/messages': 'nav.messages',
  '/app/activity': 'nav.activityLogsItem',
  '/app/settings': 'nav.settingsItem',
}

export default function Sidebar({ mobileOpen, onClose }) {
  const location = useLocation()
  const { guardedNavigate } = useNavigationGuard()
  const { user, account, logout } = useAuth()
  const [openGroups, setOpenGroups] = useState({})
  const { t } = useTranslation()
  const NAV = buildNav(t)

  useEffect(() => {
    NAV.forEach((entry) => {
      if (entry.type === 'group') {
        const isActive = entry.children.some((c) => c.path === location.pathname)
        if (isActive) setOpenGroups((prev) => ({ ...prev, [entry.key]: true }))
      }
    })
  }, [location.pathname]) // eslint-disable-line

  const go = (path) => {
    guardedNavigate(path)
    onClose?.()
  }

  const initials = (user?.full_name || user?.username || '?')
    .split(' ')
    .map((p) => p[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()

  return (
    <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
      <div className="sidebar-brand">
        <img src={logoMark} alt="Moneytracer" className="brand-logo" />
        <div className="brand-text links_name">Moneytracer</div>
      </div>

      <nav className="sidebar-nav">
        {NAV.filter((entry) => !entry.roles || entry.roles.includes(user?.role))
          .filter((entry) => !entry.accountTypes || entry.accountTypes.includes(account?.account_type))
          .map((entry) => {
          if (entry.type === 'item') {
            const active = location.pathname === entry.path
            return (
              <div
                key={entry.path}
                className={`menu-item ${active ? 'active' : ''}`}
                onClick={() => go(entry.path)}
                title={entry.label}
              >
                <NavIcon slug={entry.icon} />
                <span className="links_name">{entry.label}</span>
              </div>
            )
          }
          const open = !!openGroups[entry.key]
          return (
            <div key={entry.key}>
              <div
                className="group-header"
                onClick={() => setOpenGroups((p) => ({ ...p, [entry.key]: !p[entry.key] }))}
                title={entry.label}
              >
                <span className="group-label links_name">{entry.label}</span>
                <span className={`chevron links_name ${open ? 'open' : ''}`}>›</span>
              </div>
              <div className={`group-children ${open ? 'open' : ''}`}>
                {entry.children.map((child) => {
                  const active = location.pathname === child.path
                  return (
                    <div
                      key={child.path}
                      className={`menu-item child ${active ? 'active' : ''}`}
                      onClick={() => go(child.path)}
                      title={child.label}
                    >
                      <NavIcon slug={child.icon} />
                      <span className="links_name">{child.label}</span>
                    </div>
                  )
                })}
              </div>
            </div>
          )
        })}
      </nav>

      <div className="sidebar-footer">
        <div className="avatar" title={user?.full_name || user?.username}>{initials}</div>
        <div className="links_name" style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontWeight: 600, fontSize: 13 }}>{user?.full_name || user?.username}</div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'capitalize' }}>{user?.role}</div>
        </div>
        <button
          onClick={logout}
          title={t('nav.logOut')}
          className="links_name"
          style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: 18, padding: '4px 6px',
                   color: 'var(--text-muted)', borderRadius: 6 }}
          onMouseEnter={(e) => e.currentTarget.style.color='var(--danger)'}
          onMouseLeave={(e) => e.currentTarget.style.color='var(--text-muted)'}
        >⏻</button>
      </div>
    </aside>
  )
}

