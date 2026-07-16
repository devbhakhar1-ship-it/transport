export interface User {
  id?: string;
  mobile: string;
  name: string;
  role: 'admin' | 'user';
  created_at?: string;
}

export interface Party {
  id?: string;
  name: string;
  mobile: string;
  address: string;
  gst_no: string;
  opening_balance: number;
  status: 'active' | 'inactive';
  created_at?: string;
}

export interface Driver {
  id?: string;
  name: string;
  mobile: string;
  license_number: string;
  opening_balance: number;
  status: 'active' | 'inactive';
  created_at?: string;
}

export interface Vehicle {
  id?: string;
  vehicle_number: string;
  owner_name: string;
  driver_id?: string;
  driver_name?: string;
  vehicle_type: string;
  opening_km: number;
  status: 'active' | 'inactive';
  created_at?: string;
}

export interface Tour {
  id?: string;
  tour_number: string;
  date: string;
  party_id: string;
  party_name?: string;
  vehicle_id: string;
  vehicle_number?: string;
  driver_id: string;
  driver_name?: string;
  from_place: string;
  to_place: string;
  quantity: number;
  rate: number;
  full_rent: number;
  total_rent: number;
  remarks: string;
  status: 'running' | 'completed';
  created_at?: string;
}

export interface Expense {
  id?: string;
  tour_id: string;
  expense_head: 'Diesel' | 'Toll' | 'Driver Advance' | 'Repair' | 'Food' | 'Parking' | 'Other';
  amount: number;
  remarks: string;
  created_at?: string;
}

export interface Ledger {
  id?: string;
  entity_type: 'party' | 'driver' | 'vehicle' | 'cash';
  entity_id: string;
  entity_name?: string;
  transaction_type: 'tour' | 'expense' | 'payment';
  debit: number;
  credit: number;
  balance: number;
  tour_id?: string;
  date: string;
  remarks: string;
  created_at?: string;
}

export interface DashboardStats {
  total_tours: number;
  running_tours: number;
  completed_tours: number;
  pending_payments: number;
  today_expenses: number;
  cash_balance: number;
}