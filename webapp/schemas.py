from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, field_validator
from models import (
    RoleEnum, PaymentMode, LedgerStatus, DocumentStatus, BusinessStructure,
    AccountType, CogsMethod, ContributionStyle, CycleFrequency, GroupLoanStatus, PurchaseOrderStatus,
    LoanInterestType, LoanStatus, DeadlineType, DeadlineRecurrence, AssetType, AssetCategory,
    LedgerAccountType, Attachment, RecurringInvoice, ExchangeRate, Employee, Payslip,
    Approval, Budget,
)


# ---------- Auth / Users ----------
class UserCreate(BaseModel):
    username: str
    password: str
    full_name: Optional[str] = ""
    email: Optional[str] = ""
    role: Optional[RoleEnum] = RoleEnum.employee
    # Only meaningful on /api/auth/register (self-serve signup): which kind of
    # account this creates. Ignored elsewhere (e.g. admin creating staff).
    account_type: Optional[AccountType] = AccountType.business


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str = ""
    email: str = ""
    role: RoleEnum
    account_id: Optional[int] = None
    is_active: bool = True
    is_demo: bool = False
    profile_incomplete: bool = False
    created_at: datetime

    @field_validator("full_name", "email", mode="before")
    @classmethod
    def _none_to_empty(cls, v):
        return "" if v is None else v

    @field_validator("is_active", "is_demo", "profile_incomplete", mode="before")
    @classmethod
    def _none_to_false(cls, v):
        return False if v is None else v


class SuperadminUserOut(UserOut):
    """UserOut plus the account name, so the superadmin console can list
    every user platform-wide (across all accounts) in one flat table
    without a second lookup per row."""
    account_name: Optional[str] = None


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[RoleEnum] = None
    is_active: Optional[bool] = None


class LoginRequest(BaseModel):
    username: str
    password: str
    screen_width: Optional[int] = None
    screen_height: Optional[int] = None
    is_pwa: Optional[bool] = False
    connection_type: Optional[str] = ""


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class CompleteProfileRequest(BaseModel):
    """Fills in real details for an account created via the QR/barcode
    quick-signup shortcut, which starts with a random username/password and
    no name/email. All fields optional so the user can save progressively;
    profile_incomplete only clears once full_name and email are both set."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    new_username: Optional[str] = None
    new_password: Optional[str] = None


class QuickSignupRequest(BaseModel):
    fingerprint_hash: str
    account_type: Optional[AccountType] = AccountType.business
    screen_width: Optional[int] = None
    screen_height: Optional[int] = None
    is_pwa: Optional[bool] = False
    connection_type: Optional[str] = ""


class ForgotPasswordRequest(BaseModel):
    username_or_email: str


class ResetPasswordConfirmRequest(BaseModel):
    token: str
    new_password: str


# ---------- Customers ----------
class CustomerCreate(BaseModel):
    name: str
    phone: Optional[str] = ""
    email: Optional[str] = ""
    address: Optional[str] = ""
    tin_number: Optional[str] = ""
    notes: Optional[str] = ""


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    tin_number: Optional[str] = None
    notes: Optional[str] = None


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    email: str = ""
    address: str
    tin_number: str
    notes: str
    created_at: datetime
    # Computed, not stored columns -- filled in by the router.
    total_purchased: float = 0
    total_owed: float = 0
    last_activity: Optional[datetime] = None


class SupplierCreate(BaseModel):
    name: str
    phone: Optional[str] = ""
    email: Optional[str] = ""
    address: Optional[str] = ""
    tin_number: Optional[str] = ""
    vrn_number: Optional[str] = ""
    notes: Optional[str] = ""


class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    tin_number: Optional[str] = None
    vrn_number: Optional[str] = None
    notes: Optional[str] = None


class SupplierOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    email: str = ""
    address: str
    tin_number: str
    vrn_number: str = ""
    notes: str
    created_at: datetime
    # Computed, not stored columns -- filled in by the router.
    total_spent: float = 0
    total_owed: float = 0
    last_activity: Optional[datetime] = None


# ---------- Accounts ----------
class AccountCreate(BaseModel):
    business_structure: BusinessStructure = BusinessStructure.solo
    name: str
    tin: Optional[str] = None
    owner_full_name: str
    business_type: Optional[str] = "retail"
    region: Optional[str] = ""
    district: Optional[str] = ""
    street_address: Optional[str] = ""
    phone: Optional[str] = ""
    email: Optional[str] = ""
    logo_url: Optional[str] = ""
    tax_rate: float = 0
    invoice_prefix: Optional[str] = "INV"
    payment_terms_days: int = 7


class AccountUpdate(BaseModel):
    business_structure: Optional[BusinessStructure] = None
    name: Optional[str] = None
    tin: Optional[str] = None
    vrn: Optional[str] = None
    owner_full_name: Optional[str] = None
    business_type: Optional[str] = None
    country: Optional[str] = None  # country name, as sent by the onboarding form; resolved to country_id server-side
    region: Optional[str] = None
    district: Optional[str] = None
    street_address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    logo_url: Optional[str] = None
    tax_rate: Optional[float] = None
    currency: Optional[str] = None
    invoice_prefix: Optional[str] = None
    payment_terms_days: Optional[int] = None
    bank_name: Optional[str] = None
    bank_account_name: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_branch: Optional[str] = None
    is_active: Optional[bool] = None
    is_suspended: Optional[bool] = None
    onboarding_completed: Optional[bool] = None
    cogs_method: Optional[CogsMethod] = None
    show_quote_profit: Optional[bool] = None
    # plan / admin_notes deliberately omitted here — see update_my_account's
    # explicit block on them, same pattern as is_suspended. Tenant admins
    # change everything else on this model; those two are superadmin-only
    # (PlanUpdate / NotesUpdate below, via routers/superadmin.py).


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_type: AccountType
    business_structure: BusinessStructure
    name: str
    tin: Optional[str] = ""
    vrn: Optional[str] = ""
    owner_full_name: str
    business_type: str = "retail"
    country_id: Optional[int] = None
    revenue_authority_id: Optional[int] = None
    region: str = ""
    district: str = ""
    street_address: str = ""
    phone: str = ""
    email: str = ""
    logo_url: str = ""
    tax_rate: float = 0
    currency: str = "TZS"
    invoice_prefix: str = "INV"
    payment_terms_days: int = 7
    bank_name: Optional[str] = ""
    bank_account_name: Optional[str] = ""
    bank_account_number: Optional[str] = ""
    bank_branch: Optional[str] = ""
    is_active: bool = True
    is_suspended: bool = False
    onboarding_completed: bool = False
    created_at: datetime
    plan: Optional[str] = "free"
    cogs_method: CogsMethod = CogsMethod.accrual
    show_quote_profit: bool = False

    @field_validator(
        "name", "owner_full_name", "business_type", "region", "district",
        "street_address", "phone", "email", "logo_url", "currency", "invoice_prefix",
        mode="before",
    )
    @classmethod
    def _none_to_empty_str(cls, v):
        return "" if v is None else v

    @field_validator(
        "tax_rate", "payment_terms_days",
        mode="before",
    )
    @classmethod
    def _none_to_zero(cls, v):
        return 0 if v is None else v

    @field_validator("is_active", "is_suspended", "onboarding_completed", "show_quote_profit", mode="before")
    @classmethod
    def _none_to_false(cls, v):
        return False if v is None else v


class AccountWithUsersOut(AccountOut):
    users: List[UserOut] = []


class AccountAdminOut(AccountWithUsersOut):
    """Only used by superadmin-facing endpoints — adds admin_notes, which
    must never appear on any tenant-facing response (AccountOut/
    AccountWithUsersOut above stay as-is for that reason)."""
    admin_notes: Optional[str] = ""
    pending_deletion: bool = False
    deletion_requested_at: Optional[datetime] = None
    scheduled_purge_at: Optional[datetime] = None
    deletion_requested_by: Optional[str] = ""


class AccountTrashOut(BaseModel):
    """One row in the superadmin 'Trash' view — a soft-deleted account
    counting down to permanent purge."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    owner_full_name: str
    deletion_requested_at: Optional[datetime] = None
    scheduled_purge_at: Optional[datetime] = None
    deletion_requested_by: Optional[str] = ""
    days_remaining: int


class PlanUpdate(BaseModel):
    plan: str


class NotesUpdate(BaseModel):
    admin_notes: str


class BulkAccountIds(BaseModel):
    account_ids: List[int]


class RoleUpdate(BaseModel):
    role: RoleEnum


class AnnouncementCreate(BaseModel):
    message: str
    level: str = "info"


class AnnouncementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    message: str
    level: str
    is_active: bool
    created_by: str
    created_at: datetime


# ---------- Inventory ----------
class InventoryCreate(BaseModel):
    name: str
    sku: Optional[str] = None
    category: Optional[str] = "General"
    quantity: float = 0
    unit: Optional[str] = "pcs"
    cost_price: float = 0
    selling_price: float = 0
    reorder_point: float = 5


class InventoryUpdate(BaseModel):
    name: Optional[str] = None
    sku: Optional[str] = None
    category: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    cost_price: Optional[float] = None
    selling_price: Optional[float] = None
    reorder_point: Optional[float] = None


class InventoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    sku: Optional[str]
    category: str
    quantity: float
    unit: str
    cost_price: float
    selling_price: float
    reorder_point: float
    created_at: datetime
    updated_at: datetime


# ---------- Sales ----------
class SaleCreate(BaseModel):
    item_id: Optional[int] = None
    item_name: Optional[str] = None
    quantity: float = 1
    unit_price: Optional[float] = None
    payment_mode: PaymentMode = PaymentMode.cash
    payment_method_id: Optional[int] = None
    customer_name: Optional[str] = "Walk-in"


class SaleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_id: Optional[int]
    item_name: str
    quantity: float
    unit_price: float
    cost_price_at_sale: Optional[float] = None
    total: float
    payment_mode: PaymentMode
    payment_method_id: Optional[int] = None
    customer_name: str
    sold_by: str
    receipt_no: str
    created_at: datetime


class CheckoutLine(BaseModel):
    item_id: int
    quantity: float
    unit_price: Optional[float] = None


class CheckoutRequest(BaseModel):
    lines: List[CheckoutLine]
    payment_mode: PaymentMode = PaymentMode.cash
    payment_method_id: Optional[int] = None
    customer_name: Optional[str] = "Walk-in"
    customer_phone: Optional[str] = ""
    sale_mode: Optional[str] = "pos"  # "pos" = locked prices, "salesman" = prices editable


class CheckoutResponse(BaseModel):
    receipt_no: str
    sales: List[SaleOut]
    total: float


class PosDraftCreate(BaseModel):
    customer_name: Optional[str] = "Walk-in"
    items: List[dict]
    total_amount: float = 0


class PosDraftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_name: str
    items_json: str
    total_amount: float
    created_by: str
    created_at: datetime


# ---------- Purchases ----------
class PurchaseCreate(BaseModel):
    item_name: str
    supplier: Optional[str] = ""
    quantity: float = 1
    unit_cost: float = 0
    payment_mode: PaymentMode = PaymentMode.cash
    payment_method_id: Optional[int] = None


class PurchaseUpdate(BaseModel):
    item_name: Optional[str] = None
    supplier: Optional[str] = None
    quantity: Optional[float] = None
    unit_cost: Optional[float] = None
    payment_mode: Optional[PaymentMode] = None
    payment_method_id: Optional[int] = None


class PurchaseMultiCreate(BaseModel):
    items: List[PurchaseCreate]


class PurchaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_id: Optional[int] = None
    item_name: str
    supplier: str
    quantity: float
    unit_cost: float
    total: float
    payment_mode: PaymentMode = PaymentMode.cash
    payment_method_id: Optional[int] = None
    created_at: datetime


# ---------- Expenses ----------
class ExpenseCreate(BaseModel):
    category: Optional[str] = "General"
    description: Optional[str] = ""
    vendor_name: Optional[str] = ""
    amount: float
    expense_date: Optional[datetime] = None
    payment_method_id: Optional[int] = None
    # When a duplicate is detected (same date + description + amount as an
    # existing expense), the first save attempt is rejected so it can be
    # confirmed rather than silently double-counted. Set True to save anyway
    # — a legitimate same-day repeat (e.g. fuel bought twice) exists.
    allow_duplicate: bool = False


class ExpenseUpdate(BaseModel):
    category: Optional[str] = None
    description: Optional[str] = None
    vendor_name: Optional[str] = None
    amount: Optional[float] = None
    expense_date: Optional[datetime] = None
    payment_method_id: Optional[int] = None
    allow_duplicate: bool = False


# ---------- Bank reconciliation ----------

class ReconcilableLineOut(BaseModel):
    """One journal line on the account being reconciled, plus enough of its
    parent entry (date/description/reference) to identify it against a
    bank statement without a second lookup."""
    model_config = ConfigDict(from_attributes=True)
    line_id: int
    journal_entry_id: int
    date: datetime
    description: str
    reference: Optional[str] = None
    debit: float
    credit: float
    is_reconciled: bool
    reconciled_at: Optional[datetime] = None


class BankReconciliationComplete(BaseModel):
    statement_date: datetime
    statement_balance: float
    notes: Optional[str] = ""


class BankReconciliationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    chart_account_id: int
    statement_date: datetime
    statement_balance: float
    book_balance: float
    difference: float
    notes: str
    created_by: Optional[str] = None
    created_at: datetime


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category: str
    description: str
    vendor_name: str
    amount: float
    expense_date: datetime
    payment_method_id: Optional[int] = None
    payment_method_name: Optional[str] = None
    created_at: datetime


class OutgoingOut(BaseModel):
    id: str
    real_id: int
    type: str # "expense" or "purchase"
    date: datetime
    category: str
    vendor: str
    description: str
    amount: float
    payment_method_name: str
    payment_method_id: Optional[int] = None


class RecurringExpenseCreate(BaseModel):
    category: Optional[str] = "General"
    description: Optional[str] = ""
    vendor_name: Optional[str] = ""
    amount: float
    payment_method_id: Optional[int] = None
    frequency: str  # "weekly", "biweekly", "monthly", "quarterly", "yearly"
    interval: int = 1
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None


class RecurringExpenseUpdate(BaseModel):
    category: Optional[str] = None
    description: Optional[str] = None
    vendor_name: Optional[str] = None
    amount: Optional[float] = None
    payment_method_id: Optional[int] = None
    frequency: Optional[str] = None
    interval: Optional[int] = None
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None


class RecurringExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    category: str
    description: str
    vendor_name: str
    amount: float
    payment_method_id: Optional[int] = None
    frequency: str
    interval: int
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    last_generated: Optional[datetime] = None
    next_generation: Optional[datetime] = None
    is_active: bool
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ---------- Personal overview ----------
class VikobaMembershipSummary(BaseModel):
    group_id: int
    group_name: str
    group_role: str
    total_contributed: float
    active_loan_balance: float
    is_operated: bool = True  # True if it's a real group on the platform
    next_contribution_date: Optional[datetime] = None
    next_contribution_amount: Optional[float] = None


class CategorySpend(BaseModel):
    category_name: str
    amount: float
    percentage: float


class HealthRatios(BaseModel):
    savings_rate: float
    debt_to_income: float
    runway_months: float


class MonthlyFlow(BaseModel):
    month: str
    inflow: float
    outflow: float


class PersonalOverview(BaseModel):
    total_assets_value: float
    total_bank_debt: float
    total_owed_to_creditors: float
    total_owed_by_debtors: float
    expenses_this_month: float
    inflow_this_month: float = 0
    vikoba_memberships: List[VikobaMembershipSummary]
    savings_goal_progress: Optional[float] = None
    expense_breakdown: List[CategorySpend] = []
    health_ratios: Optional[HealthRatios] = None
    cash_flow_history: List[MonthlyFlow] = []


# ---------- Assets ----------
class AssetRevaluationHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    asset_id: int
    date: datetime
    previous_value: float
    new_value: float
    gain_loss_amount: float
    notes: str


class AssetCreate(BaseModel):
    name: str
    asset_type: AssetType = AssetType.fixed_asset
    category: AssetCategory = AssetCategory.other
    acquisition_cost: float = 0
    estimated_value: float = 0  # Initial carrying value
    salvage_value: float = 0
    useful_life_years: int = 5
    acquired_date: Optional[datetime] = None
    auto_depreciate: bool = False
    notes: Optional[str] = ""


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    asset_type: Optional[AssetType] = None
    category: Optional[AssetCategory] = None
    acquisition_cost: Optional[float] = None
    estimated_value: Optional[float] = None
    salvage_value: Optional[float] = None
    useful_life_years: Optional[int] = None
    acquired_date: Optional[datetime] = None
    auto_depreciate: Optional[bool] = None
    notes: Optional[str] = None


class AssetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    asset_type: AssetType
    category: AssetCategory
    acquisition_cost: float
    estimated_value: float
    salvage_value: float
    useful_life_years: int
    acquired_date: Optional[datetime] = None
    last_revaluation_date: Optional[datetime] = None
    auto_depreciate: bool = False
    notes: str
    created_at: datetime
    revaluation_history: List[AssetRevaluationHistoryOut] = []


class AssetRevaluationCreate(BaseModel):
    new_value: float
    notes: Optional[str] = ""


# ---------- Bank Loans ----------
class BankLoanCreate(BaseModel):
    lender_name: str
    principal: float
    interest_type: LoanInterestType = LoanInterestType.simple
    annual_rate: float = 0
    start_date: datetime
    due_day_of_month: int = 1
    term_months: Optional[int] = None
    grace_period_days: int = 0
    notes: Optional[str] = ""


class BankLoanUpdate(BaseModel):
    lender_name: Optional[str] = None
    principal: Optional[float] = None
    interest_type: Optional[LoanInterestType] = None
    annual_rate: Optional[float] = None
    start_date: Optional[datetime] = None
    due_day_of_month: Optional[int] = None
    term_months: Optional[int] = None
    grace_period_days: Optional[int] = None
    status: Optional[LoanStatus] = None
    notes: Optional[str] = None


class BankLoanPaymentUpdate(BaseModel):
    amount: Optional[float] = None
    paid_at: Optional[datetime] = None
    payment_method_id: Optional[int] = None


class BankLoanPaymentCreate(BaseModel):
    amount: float
    payment_method_id: Optional[int] = None
    paid_at: Optional[datetime] = None


class BankLoanPaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: float
    interest_portion: float
    principal_portion: float
    balance_after: float
    payment_method_id: Optional[int] = None
    paid_at: datetime


class BankLoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    lender_name: str
    principal: float
    interest_type: LoanInterestType
    annual_rate: float
    start_date: datetime
    due_day_of_month: int
    term_months: Optional[int] = None
    grace_period_days: int
    status: LoanStatus
    notes: str
    created_at: datetime
    payments: List[BankLoanPaymentOut] = []

    # Calculated fields (not stored in DB)
    outstanding_principal: float = 0
    accrued_interest: float = 0
    total_balance: float = 0
    days_overdue: int = 0


class LoanRoadmapEntry(BaseModel):
    period: int
    date: datetime
    interest: float
    principal: float
    payment: float
    balance: float


# ---------- Compliance Deadlines ----------
class ComplianceDeadlineCreate(BaseModel):
    deadline_type: DeadlineType = DeadlineType.custom
    label: str
    due_date: datetime
    recurrence: DeadlineRecurrence = DeadlineRecurrence.monthly
    notes: Optional[str] = ""


class ComplianceDeadlineUpdate(BaseModel):
    label: Optional[str] = None
    due_date: Optional[datetime] = None
    recurrence: Optional[DeadlineRecurrence] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class ComplianceDeadlineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    deadline_type: DeadlineType
    label: str
    due_date: datetime
    recurrence: DeadlineRecurrence
    is_active: bool
    notes: str
    created_at: datetime


# ---------- Fiscal Periods ----------
class FiscalPeriodCreate(BaseModel):
    name: str
    start_date: datetime
    end_date: datetime


class FiscalPeriodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    start_date: datetime
    end_date: datetime
    status: str
    closed_by: Optional[str] = None
    closed_at: Optional[datetime] = None
    created_at: datetime


# ---------- Ledgers ----------
class DebtorItemIn(BaseModel):
    item_id: Optional[int] = None  # set when picked from inventory; omit for a freehand line
    description: str
    quantity: float = 1
    unit_price: float = 0


class DebtorItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_id: Optional[int] = None
    description: str
    quantity: float
    unit_price: float


class DebtorCreate(BaseModel):
    name: str
    phone: Optional[str] = ""
    tin_number: Optional[str] = ""
    total_owed: float = 0
    note: Optional[str] = ""
    adjustment_reason: Optional[str] = ""
    items: List[DebtorItemIn] = []


class DebtorUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    tin_number: Optional[str] = None
    total_owed: Optional[float] = None
    note: Optional[str] = None
    adjustment_reason: Optional[str] = None
    items: Optional[List[DebtorItemIn]] = None  # omit to leave items untouched; [] clears them


class DebtorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    tin_number: str = ""
    total_owed: float
    amount_paid: float
    status: LedgerStatus
    note: str
    adjustment_reason: str = ""
    created_at: datetime
    items: List[DebtorItemOut] = []


class CustomerMonthlyIncome(BaseModel):
    month: str          # e.g. "2026-04"
    total: float


class CustomerProfile(BaseModel):
    customer_id: int
    customer_name: str
    phone: str = ""
    email: str = ""
    address: str = ""
    tin: str = ""
    vrn: str = ""
    notes: str = ""
    # Credit vs debit at a glance: total_purchased is what the business has
    # earned from this customer (Sale totals); outstanding_receivables is
    # what the customer still owes (unpaid Debtor balance) — see
    # routers/customers.py customer_profile() for how each is computed.
    total_purchased: float = 0
    outstanding_receivables: float
    income_last_6_months: List[CustomerMonthlyIncome]
    total_income_last_6_months: float
    invoices: List["InvoiceOut"] = []
    quotations: List["QuotationOut"] = []
    debts: List[DebtorOut] = []


class SupplierMonthlySpend(BaseModel):
    month: str          # e.g. "2026-04"
    total: float


class SupplierProfile(BaseModel):
    supplier_id: int
    supplier_name: str
    phone: str = ""
    email: str = ""
    address: str = ""
    tin: str = ""
    vrn: str = ""
    notes: str = ""
    # total_spent is what the business has paid this supplier (received
    # Purchase totals); outstanding_payables is what the business still
    # owes them (unpaid Creditor balance) — the supplier-side mirror of
    # CustomerProfile's total_purchased/outstanding_receivables.
    total_spent: float = 0
    outstanding_payables: float
    spend_last_6_months: List[SupplierMonthlySpend]
    total_spend_last_6_months: float
    purchase_orders: List["PurchaseOrderOut"] = []
    purchases: List[PurchaseOut] = []
    payables: List["CreditorOut"] = []


class CustomerStatementEntry(BaseModel):
    date: datetime
    description: str
    reference: str = ""
    invoiced: float = 0
    received: float = 0
    balance: float


class CustomerStatement(BaseModel):
    customer_name: str
    date_from: datetime
    date_to: datetime
    opening_balance: float
    invoiced_amount: float
    amount_received: float
    balance_due: float
    entries: List[CustomerStatementEntry]


class CreditorItemIn(BaseModel):
    item_id: Optional[int] = None  # set when picked from inventory; omit for a freehand line
    description: str
    quantity: float = 1
    unit_price: float = 0


class CreditorItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_id: Optional[int] = None
    description: str
    quantity: float
    unit_price: float


class CreditorCreate(BaseModel):
    name: str
    phone: Optional[str] = ""
    tin_number: Optional[str] = ""
    total_owed: float = 0
    note: Optional[str] = ""
    adjustment_reason: Optional[str] = ""
    items: List[CreditorItemIn] = []


class CreditorUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    tin_number: Optional[str] = None
    total_owed: Optional[float] = None
    note: Optional[str] = None
    adjustment_reason: Optional[str] = None
    items: Optional[List[CreditorItemIn]] = None  # omit to leave items untouched; [] clears them


class CreditorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    tin_number: str = ""
    total_owed: float
    amount_paid: float
    status: LedgerStatus
    note: str
    adjustment_reason: str = ""
    created_at: datetime
    items: List[CreditorItemOut] = []


# ---------- Debtor <-> Creditor reconciliation (same real-world party can be   ----------
# ---------- both a debtor and a creditor; tied together by phone or TIN)      ----------

class ReconciliationEntry(BaseModel):
    date: datetime
    kind: str            # "debit" (they owe us — Debtor row) | "credit" (we owe them — Creditor row)
    doc_no: str           # e.g. "DN-000012" / "CN-000003"
    reference: str = ""   # receipt/PO number, note text
    amount: float          # total_owed for this row
    paid: float             # amount_paid for this row
    balance: float           # running net balance after this entry (+ve = they owe us)
    source_id: int
    source_table: str    # "debtors" | "creditors"


class ReconciliationStatement(BaseModel):
    party_name: str
    phone: str = ""
    tin_number: str = ""
    matched_on: str = ""      # "phone" | "tin" | "phone+tin"
    total_debit: float          # sum of Debtor.total_owed matched
    total_credit: float          # sum of Creditor.total_owed matched
    net_balance: float            # +ve = customer/party owes us, -ve = we owe them
    entries: List[ReconciliationEntry]


class ReconciliationOffsetRequest(BaseModel):
    phone: Optional[str] = None
    tin: Optional[str] = None
    amount: Optional[float] = None
    note: Optional[str] = ""


class ReconciliationOffsetResponse(BaseModel):
    success: bool
    offset_amount: float
    party_name: str
    message: str


class LedgerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    total_owed: float
    amount_paid: float
    status: LedgerStatus
    note: str
    created_at: datetime


class PaymentRequest(BaseModel):
    amount: float
    method: Optional[str] = "cash"
    note: Optional[str] = ""
    paid_at: Optional[datetime] = None  # back-date a payment recorded late; defaults to now


class StatementLine(BaseModel):
    date: Optional[datetime] = None
    kind: str  # "charge" | "adjustment" | "payment" | "opening"
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    charge: float = 0       # increases the balance
    payment: float = 0      # reduces the balance
    balance: float = 0      # running balance after this line
    method: str = ""
    note: str = ""
    recorded_by: str = ""


class StockReceiptLine(BaseModel):
    date: Optional[datetime] = None
    item_name: str
    quantity: float
    unit_cost: float
    total: float


class PartyStatement(BaseModel):
    party_type: str  # "debtor" | "creditor"
    id: int
    name: str
    phone: str = ""
    tin_number: str = ""
    note: str = ""
    created_at: Optional[datetime] = None
    items_subtotal: float
    adjustment: float
    adjustment_reason: str = ""
    total_owed: float
    total_paid: float
    balance: float
    status: str
    payments_count: int
    payments_match: bool  # does the sum of payment rows equal the stored Amount Paid?
    payments_sum: float
    lines: List[StatementLine]
    stock_receipts: List[StockReceiptLine] = []


# ---------- Activity ----------
class ActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: Optional[int] = None
    username: str
    action: str
    details: str
    created_at: datetime


class LoginSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: Optional[int] = None
    account_id: Optional[int] = None
    username: Optional[str] = ""
    ip_address: Optional[str] = ""
    city: Optional[str] = ""
    region: Optional[str] = ""
    country: Optional[str] = ""
    isp: Optional[str] = ""
    device_type: Optional[str] = ""
    os: Optional[str] = ""
    browser: Optional[str] = ""
    accept_language: Optional[str] = ""
    screen_width: Optional[int] = None
    screen_height: Optional[int] = None
    is_pwa: bool = False
    connection_type: Optional[str] = ""
    event: Optional[str] = "login"
    created_at: datetime


class SuperadminAuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    actor_username: str
    action: str
    target_account_id: Optional[int] = None
    target_user_id: Optional[int] = None
    target_label: str
    details: str
    created_at: datetime


# ---------- Support messages (tenant <-> superadmin) ----------
class SupportMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender_username: str
    sender_is_superadmin: bool
    body: str
    attachment_type: Optional[str] = None
    attachment_id: Optional[int] = None
    created_at: datetime


class SupportThreadCreate(BaseModel):
    subject: str = ""
    body: str
    recipient_account_id: Optional[int] = None  # None = Support
    attachment_type: Optional[str] = None
    attachment_id: Optional[int] = None


class MessageCreate(BaseModel):
    body: str
    attachment_type: Optional[str] = None
    attachment_id: Optional[int] = None


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    thread_id: int
    sender_username: str
    sender_account_id: Optional[int] = None
    is_from_superadmin: bool = False
    body: str
    attachment_type: Optional[str] = None
    attachment_id: Optional[int] = None
    created_at: datetime

    @field_validator("sender_username", "body", mode="before")
    @classmethod
    def _none_to_empty(cls, v):
        return "" if v is None else v

    @field_validator("is_from_superadmin", mode="before")
    @classmethod
    def _none_to_false(cls, v):
        return False if v is None else v


class MessageThreadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    creator_account_id: Optional[int] = None
    recipient_account_id: Optional[int] = None
    subject: Optional[str] = ""
    status: Optional[str] = "open"
    unread: bool = False  # Set by router based on user perspective
    last_message_at: Optional[datetime] = None
    last_message_preview: Optional[str] = ""
    created_at: Optional[datetime] = None
    messages: List[MessageOut] = []

    # Partner info
    partner_name: Optional[str] = ""
    is_support: bool = False

    @field_validator("subject", "status", "last_message_preview", "partner_name", mode="before")
    @classmethod
    def _none_to_empty(cls, v):
        return "" if v is None else v

    @field_validator("unread", "is_support", mode="before")
    @classmethod
    def _none_to_false(cls, v):
        return False if v is None else v


# SupportThreadOut — restored 2026-09-03: the "Unified Messaging" refactor
# (commits 0e7d172/a9a0d13/07d818d/08a260c) introduced MessageThread/Message
# to replace the tenant<->superadmin support flow, but deleted this class
# while SuperadminSupportThreadOut still inherits from it and
# routers/superadmin.py's legacy /support/threads* endpoints (SupportThread
# model, still present in models.py) still return it. Deleting the class
# without removing every reference to it took the whole API down at
# startup (NameError on this module's own import), since nothing else in
# schemas.py could load until this line evaluated cleanly. Restored
# verbatim to match the still-existing SupportThread model's columns.
# If/when the legacy support-thread endpoints in superadmin.py are migrated
# over to MessageThread too, this class (and SupportThreadCreate above,
# also currently unused dead weight) can come out then — but doing that
# is a separate, deliberate change, not a hotfix.
# SupportMessageCreate — restored alongside SupportThreadOut above; same
# missing-class-broke-startup issue. superadmin.py's reply_to_support_thread
# only reads payload.body, so this is intentionally minimal.
class SupportMessageCreate(BaseModel):
    body: str


class SupportThreadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    subject: str
    status: str
    unread_by_superadmin: bool
    unread_by_tenant: bool
    last_message_at: datetime
    last_message_preview: str
    created_at: datetime
    messages: List[SupportMessageOut] = []


class SuperadminSupportThreadOut(SupportThreadOut):
    account_name: Optional[str] = None


# ---------- Admin: user profile ----------
class UserProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str
    email: str
    role: RoleEnum
    is_active: bool
    is_demo: bool
    created_at: datetime


class AdminPasswordReset(BaseModel):
    new_password: str


# ---------- Invoices & Quotations (shared line-item shape) ----------
class DocumentLineIn(BaseModel):
    description: str
    quantity: float = 1
    unit_price: float = 0
    # Set when this line was picked from the inventory dropdown; left null
    # for a freehand line (a service, a one-off item not tracked in stock).
    item_id: Optional[int] = None


class DocumentLineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    description: str
    quantity: float
    unit_price: float
    total: float
    item_id: Optional[int] = None
    # Snapshot of the linked inventory item's cost at save time — see
    # models.QuotationItem.cost_price docstring. Populated for quotation
    # lines; always 0 for invoice/purchase-order lines today since only
    # quotations.py currently snapshots it (same shared schema, unused
    # column elsewhere). Exists purely to let the frontend compute a
    # per-line profit figure for Account.show_quote_profit — the PDF
    # renderer never reads this field.
    cost_price: float = 0

    # Same nullable-column-vs-required-field guard as PurchaseOrderOut below —
    # this schema is shared by invoice/quotation/purchase-order line items,
    # all backed by columns with default="" / default=0 but no NOT NULL
    # constraint, so a legacy row with a real NULL shouldn't break the whole
    # parent list response.
    @field_validator("description", mode="before")
    @classmethod
    def _none_to_empty_str(cls, v):
        return "" if v is None else v

    @field_validator("quantity", "unit_price", "total", "cost_price", mode="before")
    @classmethod
    def _none_to_zero(cls, v):
        return 0 if v is None else v


class InvoiceCreate(BaseModel):
    customer_name: str = "Walk-in"
    customer_phone: Optional[str] = ""
    customer_address: Optional[str] = ""
    customer_tin: Optional[str] = ""
    customer_vrn: Optional[str] = ""
    # The date printed on the invoice itself. Optional — defaults to "now" at
    # creation time, same as before — but lets a user backdate/postdate an
    # invoice (e.g. entering a paper invoice written up last week) instead of
    # being stuck with whatever moment they clicked Save.
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    po_number: Optional[str] = ""
    tax_rate: float = 0
    discount: float = 0
    notes: Optional[str] = ""
    items: List[DocumentLineIn] = []
    status: Optional[str] = None # Optional status override (e.g. 'draft')


class InvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    invoice_no: str
    customer_name: str
    customer_phone: str
    customer_address: str
    customer_tin: Optional[str] = ""
    customer_vrn: Optional[str] = ""
    due_date: Optional[datetime] = None
    po_number: Optional[str] = ""
    verify_token: Optional[str] = None
    subtotal: float
    tax_rate: float
    tax_amount: float
    discount: float
    total: float
    notes: str
    status: DocumentStatus
    converted_to_sale: bool = False
    created_by: str
    created_at: datetime
    items: List[DocumentLineOut] = []


class InvoiceUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_address: Optional[str] = None
    customer_tin: Optional[str] = None
    customer_vrn: Optional[str] = None
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    po_number: Optional[str] = None
    tax_rate: Optional[float] = None
    discount: Optional[float] = None
    notes: Optional[str] = None
    items: Optional[List[DocumentLineIn]] = None


class PurchaseOrderCreate(BaseModel):
    supplier_name: str = ""
    supplier_phone: Optional[str] = ""
    supplier_email: Optional[str] = ""
    supplier_address: Optional[str] = ""
    supplier_tin: Optional[str] = ""
    supplier_vrn: Optional[str] = ""
    expected_date: Optional[datetime] = None
    tax_rate: float = 0
    discount: float = 0
    notes: Optional[str] = ""
    payment_mode: PaymentMode = PaymentMode.cash
    items: List[DocumentLineIn] = []
    status: Optional[str] = None # Optional status override (e.g. 'draft')


class PurchaseOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    po_no: str
    supplier_name: str
    supplier_phone: str
    supplier_email: Optional[str] = ""
    supplier_address: str
    supplier_tin: Optional[str] = ""
    supplier_vrn: Optional[str] = ""
    expected_date: Optional[datetime] = None
    subtotal: float
    tax_rate: float
    tax_amount: float
    discount: float
    total: float
    notes: str
    payment_mode: PaymentMode = PaymentMode.cash
    status: PurchaseOrderStatus
    converted_to_purchase: bool = False
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_by: str
    created_at: datetime
    items: List[DocumentLineOut] = []

    # DB columns backing these fields are nullable (default="" is only
    # applied on INSERT, not enforced as NOT NULL) — a row saved through any
    # older code path or a direct DB edit can have NULL here even though the
    # schema below requires a str. Without this, FastAPI/Pydantic raises a
    # validation error while serializing the response, which (depending on
    # the CORS middleware's handling of error responses) can surface to the
    # browser as a generic "Could not reach the server" fetch failure rather
    # than a visible 500 — coerce None -> "" / 0 here so a single legacy row
    # never breaks the whole list endpoint.
    @field_validator(
        "po_no", "supplier_name", "supplier_phone", "supplier_address", "notes", "created_by",
        mode="before",
    )
    @classmethod
    def _none_to_empty_str(cls, v):
        return "" if v is None else v

    @field_validator("subtotal", "tax_rate", "tax_amount", "discount", "total", mode="before")
    @classmethod
    def _none_to_zero(cls, v):
        return 0 if v is None else v

    @field_validator("payment_mode", mode="before")
    @classmethod
    def _none_to_cash(cls, v):
        return PaymentMode.cash if v is None else v


class PurchaseOrderUpdate(BaseModel):
    supplier_name: Optional[str] = None
    supplier_phone: Optional[str] = None
    supplier_email: Optional[str] = None
    supplier_address: Optional[str] = None
    supplier_tin: Optional[str] = None
    supplier_vrn: Optional[str] = None
    expected_date: Optional[datetime] = None
    tax_rate: Optional[float] = None
    discount: Optional[float] = None
    payment_mode: Optional[PaymentMode] = None
    notes: Optional[str] = None
    items: Optional[List[DocumentLineIn]] = None


class QuotationCreate(BaseModel):
    customer_name: str = "Walk-in"
    customer_phone: Optional[str] = ""
    customer_address: Optional[str] = ""
    tax_rate: float = 0
    discount: float = 0
    notes: Optional[str] = ""
    # The date printed on the quotation/proforma itself. Optional — defaults
    # to "now" at creation time, same as before — but lets a user set it
    # manually (e.g. backdating a quote written up on paper last week)
    # instead of always being stuck with the moment they clicked Save.
    doc_date: Optional[datetime] = None
    valid_days: Optional[int] = 14
    # "quotation" | "proforma" | "proforma_invoice" — see models.QuotationDocType.
    doc_type: Optional[str] = "quotation"
    items: List[DocumentLineIn] = []


class QuotationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    quote_no: str
    customer_name: str
    customer_phone: str
    customer_address: str
    subtotal: float
    tax_rate: float
    tax_amount: float
    discount: float
    total: float
    notes: str
    valid_until: Optional[datetime]
    doc_type: str
    status: DocumentStatus
    created_by: str
    created_at: datetime
    items: List[DocumentLineOut] = []


class QuotationUpdate(BaseModel):
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_address: Optional[str] = None
    doc_date: Optional[datetime] = None
    valid_days: Optional[int] = None
    tax_rate: Optional[float] = None
    discount: Optional[float] = None
    notes: Optional[str] = None
    # "quotation" | "proforma" | "proforma_invoice" — lets an existing
    # record be switched between headings without touching its items/number.
    doc_type: Optional[str] = None
    items: Optional[List[DocumentLineIn]] = None


class ReminderCreate(BaseModel):
    text: str
    due_at: Optional[datetime] = None


class ReminderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    due_at: Optional[datetime]
    is_done: bool
    created_by: str
    created_at: datetime


# ---------- Community-based informal finance ----------
class CommunityGroupSetup(BaseModel):
    """Steps 1-3 of the community onboarding wizard, submitted together as one
    call once the account exists (mirrors the business onboarding pattern)."""
    name: str
    registration_number: Optional[str] = ""
    group_type: Optional[str] = ""  # cultural label only: VICOBA, Vibati, Chama, etc.
    region: Optional[str] = ""
    district: Optional[str] = ""
    contribution_style: ContributionStyle = ContributionStyle.fixed
    contribution_amount: Optional[float] = None
    currency: Optional[str] = "TZS"
    cycle_frequency: CycleFrequency = CycleFrequency.monthly
    meeting_day: Optional[str] = ""
    rotation_enabled: bool = False
    lending_enabled: bool = False


class CommunityGroupUpdate(BaseModel):
    name: Optional[str] = None
    registration_number: Optional[str] = None
    group_type: Optional[str] = None
    region: Optional[str] = None
    district: Optional[str] = None
    contribution_style: Optional[ContributionStyle] = None
    contribution_amount: Optional[float] = None
    currency: Optional[str] = None
    cycle_frequency: Optional[CycleFrequency] = None
    meeting_day: Optional[str] = None
    rotation_enabled: Optional[bool] = None
    lending_enabled: Optional[bool] = None


class SavingsGroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    registration_number: str
    group_type: str
    region: str
    district: str
    contribution_style: ContributionStyle
    contribution_amount: Optional[float]
    currency: str
    cycle_frequency: CycleFrequency
    meeting_day: str
    rotation_enabled: bool
    lending_enabled: bool
    created_at: datetime


class GroupMemberCreate(BaseModel):
    name: str
    age: Optional[int] = None
    phone: Optional[str] = ""
    group_role: str = "member"  # 'chairman' | 'treasurer' | 'secretary' | 'member'
    is_recorder: bool = False


class GroupMemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    age: Optional[int] = None
    phone: str
    group_role: str
    is_recorder: bool
    has_login: bool = False
    joined_at: datetime


class MemberLoginCreate(BaseModel):
    """Recorder creates these directly for a member — no OTP/WhatsApp self-service."""
    username: str
    password: str


class ContributionCreate(BaseModel):
    member_id: int
    cycle_label: str
    amount: float


class ContributionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    group_id: int
    member_id: int
    cycle_label: str
    amount: float
    recorded_by: str
    created_at: datetime


class PayoutCreate(BaseModel):
    member_id: int
    cycle_label: str
    amount: float


class PayoutOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    group_id: int
    member_id: int
    cycle_label: str
    amount: float
    recorded_by: str
    created_at: datetime


class GroupLoanCreate(BaseModel):
    member_id: int
    principal: float
    interest_rate: float = 0


class GroupLoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    group_id: int
    member_id: int
    principal: float
    interest_rate: float
    balance: float
    status: GroupLoanStatus
    issued_at: datetime


class GroupLoanRepaymentCreate(BaseModel):
    amount: float


class GroupLoanRepaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loan_id: int
    amount: float
    created_at: datetime


class CommunitySummary(BaseModel):
    member_count: int
    total_contributions: float
    total_payouts: float
    total_loans_outstanding: float
    rotation_enabled: bool
    lending_enabled: bool


# ---------------------------------------------------------------------------
# Personal spending track
# ---------------------------------------------------------------------------

class SpendingCategoryCreate(BaseModel):
    name: str
    icon: str = ""
    monthly_budget: float = 0


class SpendingCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    icon: str
    monthly_budget: float
    is_default: bool


class SpendingTransactionCreate(BaseModel):
    category_id: int
    amount: float
    note: str = ""
    tag: Optional[str] = None  # "necessary" | "impulse", habit mode only


class SpendingTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category_id: int
    amount: float
    note: str
    tag: Optional[str]
    spent_at: datetime


class SpendingTransactionUpdate(BaseModel):
    category_id: Optional[int] = None
    amount: Optional[float] = None
    note: Optional[str] = None
    tag: Optional[str] = None


class SpendingCategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    monthly_budget: Optional[float] = None


class EnvelopeCategorySummary(BaseModel):
    category_id: int
    category_name: str
    budget: float
    spent: float
    remaining: float


class EnvelopeSummary(BaseModel):
    categories: List[EnvelopeCategorySummary]
    safe_to_spend_today: float


class HabitSummary(BaseModel):
    this_week_impulse_pct: float
    last_week_impulse_pct: float
    change_vs_last_week: float


class SpendingGroupCreate(BaseModel):
    name: str
    goal_amount: float
    target_date: Optional[datetime] = None


class SpendingGroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    goal_amount: float
    target_date: Optional[datetime]
    invite_code: str
    created_at: datetime


class SpendingGroupContributionCreate(BaseModel):
    amount: float


class SpendingGroupProgress(BaseModel):
    total_saved: float
    goal_amount: float
    percent: float
    member_count: int
    members_on_track: int


class SavingsSchemeProfileCreate(BaseModel):
    name: str
    group_type: str = ""
    contribution_amount: Optional[float] = None
    cycle_frequency: str = "monthly"
    total_contributed: Optional[float] = 0
    active_loan_balance: Optional[float] = 0
    member_names: str = ""
    notes: str = ""


class SavingsSchemeProfileUpdate(BaseModel):
    name: Optional[str] = None
    group_type: Optional[str] = None
    contribution_amount: Optional[float] = None
    cycle_frequency: Optional[str] = None
    total_contributed: Optional[float] = None
    active_loan_balance: Optional[float] = None
    member_names: Optional[str] = None
    notes: Optional[str] = None


class SavingsSchemeProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    group_type: str
    contribution_amount: Optional[float]
    cycle_frequency: str
    total_contributed: float
    active_loan_balance: float
    member_names: str
    notes: str
    created_at: datetime


# ---------------------------------------------------------------------------
# Smart tracking (rule-based, no external AI)
# ---------------------------------------------------------------------------

class CategorySuggestion(BaseModel):
    category_id: Optional[int]
    category_name: Optional[str]
    confidence: str  # "high" | "low" | "none"


class RecurringExpense(BaseModel):
    category_id: int
    category_name: str
    typical_amount: float
    typical_day_of_month: int
    last_seen: datetime
    occurrences: int


class SpendingAlert(BaseModel):
    type: str  # "spike" | "projected_overspend" | "small_leaks"
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    message: str
    severity: str  # "info" | "warning"


class SmartInsights(BaseModel):
    alerts: List[SpendingAlert]
    recurring: List[RecurringExpense]


# ---------------------------------------------------------------------------
# Chart of Accounts & General Ledger
# ---------------------------------------------------------------------------

class ChartOfAccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    code: str
    name: str
    account_type: LedgerAccountType
    parent_id: Optional[int] = None
    is_active: bool
    balance: float = 0  # Running balance computed from journal lines
    children: List['ChartOfAccountOut'] = []  # Nested structure for tree view


ChartOfAccountOut.model_rebuild()
CustomerProfile.model_rebuild()
SupplierProfile.model_rebuild()


class PaymentMethodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    chart_account_id: int
    chart_account_code: str = ""
    chart_account_name: str = ""
    is_credit: bool
    is_active: bool
    sort_order: int


class PaymentMethodCreate(BaseModel):
    name: str
    chart_account_id: int
    is_credit: bool = False
    sort_order: int = 0


class PaymentMethodUpdate(BaseModel):
    name: Optional[str] = None
    chart_account_id: Optional[int] = None
    is_credit: Optional[bool] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class JournalLineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    chart_account_id: int
    account_code: str
    account_name: str
    debit: float
    credit: float
    description: Optional[str] = None
    # Cumulative signed balance for this account as of this line, computed
    # server-side (see ledger.signed_balance) — only populated when the
    # request filtered to a single account_id_filter, where "running
    # balance" is a meaningful concept. Null in the unfiltered/multi-account
    # view, where the frontend shows a plain chronological journal instead
    # of pretending to have one true "balance" across unrelated accounts.
    running_balance: Optional[float] = None


class JournalEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    date: datetime
    description: str
    reference: Optional[str] = None
    created_by: Optional[str] = None
    is_locked: bool
    is_reversal: bool
    is_voided: bool
    reversed_entry_id: Optional[int] = None
    lines: List[JournalLineOut] = []


class JournalEntryCreate(BaseModel):
    date: Optional[datetime] = None
    description: str
    reference: Optional[str] = None
    lines: List[dict]  # Each: {"account_id": int, "debit": float, "credit": float}


# ---------------------------------------------------------------------------
# Document Attachments
# ---------------------------------------------------------------------------

class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    entity_type: str
    entity_id: int
    file_url: str
    file_name: str
    mime_type: str
    file_size: int
    uploaded_by: Optional[str] = None
    uploaded_at: datetime


class AttachmentCreate(BaseModel):
    entity_type: str  # "expense", "purchase", "invoice"
    entity_id: int
    file_url: str
    file_name: str
    mime_type: str
    file_size: int


# ---------------------------------------------------------------------------
# Recurring Invoices
# ---------------------------------------------------------------------------

class RecurringInvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    customer_id: int
    name: str
    description: Optional[str] = None
    line_items: str  # JSON string
    frequency: str
    interval: int
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None
    last_generated: Optional[datetime] = None
    next_generation: Optional[datetime] = None
    is_active: bool
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class RecurringInvoiceCreate(BaseModel):
    customer_id: int
    name: str
    description: Optional[str] = None
    line_items: List[dict]  # Array of {item_id, description, quantity, unit_price}
    frequency: str  # "weekly", "biweekly", "monthly", "quarterly", "yearly"
    interval: int = 1
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    start_date: datetime
    end_date: Optional[datetime] = None


class RecurringInvoiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    line_items: Optional[List[dict]] = None
    frequency: Optional[str] = None
    interval: Optional[int] = None
    day_of_month: Optional[int] = None
    day_of_week: Optional[str] = None
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None


# ---------------------------------------------------------------------------
# Multi-Currency (Exchange Rates)
# ---------------------------------------------------------------------------

class ExchangeRateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    base_currency: str
    target_currency: str
    rate: float
    effective_date: datetime
    source: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime


class ExchangeRateCreate(BaseModel):
    base_currency: str  # e.g., "TZS", "USD", "EUR"
    target_currency: str
    rate: float
    effective_date: datetime
    source: Optional[str] = "manual"


# ---------------------------------------------------------------------------
# Payroll
# ---------------------------------------------------------------------------

class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    user_id: Optional[int] = None
    employee_number: str
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    hire_date: datetime
    position: Optional[str] = None
    department: Optional[str] = None
    employment_type: Optional[str] = None
    is_active: bool
    salary: float
    pay_frequency: str
    tax_id: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class EmployeeCreate(BaseModel):
    user_id: Optional[int] = None
    employee_number: str
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    hire_date: datetime
    position: Optional[str] = None
    department: Optional[str] = None
    employment_type: Optional[str] = None
    salary: float
    pay_frequency: str = "monthly"
    tax_id: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None


class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None
    employment_type: Optional[str] = None
    is_active: Optional[bool] = None
    salary: Optional[float] = None
    pay_frequency: Optional[str] = None
    tax_id: Optional[str] = None
    bank_name: Optional[str] = None
    bank_account: Optional[str] = None


class PayslipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    employee_id: int
    period_start: datetime
    period_end: datetime
    pay_date: datetime
    gross_pay: float
    basic_salary: float
    overtime: float
    bonuses: float
    allowances: float
    paye_tax: float
    social_security: float
    pension: float
    other_deductions: float
    total_deductions: float
    net_pay: float
    status: str
    notes: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class PayslipCreate(BaseModel):
    employee_id: int
    period_start: datetime
    period_end: datetime
    pay_date: datetime
    basic_salary: float
    overtime: float = 0
    bonuses: float = 0
    allowances: float = 0
    paye_tax: float = 0
    social_security: float = 0
    pension: float = 0
    other_deductions: float = 0
    notes: Optional[str] = None


class BatchPayrollCreate(BaseModel):
    period_start: datetime
    period_end: datetime
    pay_date: datetime
    notes: Optional[str] = None


# ---------------------------------------------------------------------------
# Approvals & Budgets (Phase 6)
# ---------------------------------------------------------------------------

class ApprovalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    entity_type: str
    entity_id: int
    requested_by: str
    requested_at: datetime
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejected_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    status: str
    amount: float
    reason: Optional[str] = None
    created_at: datetime


class ApprovalCreate(BaseModel):
    entity_type: str
    entity_id: int
    amount: float


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    account_id: int
    period_type: str
    year: int
    month: Optional[int] = None
    quarter: Optional[int] = None
    category: str
    budgeted_amount: float
    actual_amount: float
    variance: float
    is_active: bool
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class BudgetCreate(BaseModel):
    period_type: str  # "monthly", "quarterly", "yearly"
    year: int
    month: Optional[int] = None
    quarter: Optional[int] = None
    category: str
    budgeted_amount: float


class BudgetUpdate(BaseModel):
    budgeted_amount: Optional[float] = None
    actual_amount: Optional[float] = None
    is_active: Optional[bool] = None
