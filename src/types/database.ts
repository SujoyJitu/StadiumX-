export type Json = string | number | boolean | null | { [key: string]: Json | undefined } | Json[];

type Table<Row, Insert = Partial<Row>, Update = Partial<Row>> = {
  Row: Row;
  Insert: Insert;
  Update: Update;
  Relationships: [];
};

export type Database = {
  public: {
    Tables: {
      profiles: Table<{ id: string; email: string; full_name: string; created_at: string; updated_at: string }, { id: string; email: string; full_name?: string; created_at?: string; updated_at?: string }, { email?: string; full_name?: string; updated_at?: string }>;
      stadiums: Table<{ id: string; name: string; location: string | null; created_at: string; updated_at: string }>;
      matches: Table<{ id: string; stadium_id: string; home_team: string; away_team: string; starts_at: string; status: "scheduled" | "cancelled"; created_at: string; updated_at: string }>;
      seats: Table<{ id: string; stadium_id: string; stand: string; section: string; row_number: number; seat_number: number; price: number; status: "available" | "reserved" | "sold" | "blocked"; created_at: string; updated_at: string }>;
      bookings: Table<{ id: string; user_id: string; match_id: string; status: "pending" | "confirmed" | "cancelled" | "expired"; total_price: number; currency: string; created_at: string; updated_at: string }>;
      booking_seats: Table<{ id: string; booking_id: string; seat_id: string; unit_price: number; created_at: string }>;
    };
    Views: Record<string, never>;
    Functions: {
      create_booking: { Args: { p_user_id: string; p_match_id: string; p_seat_ids: string[] }; Returns: string };
    };
    Enums: Record<string, never>;
    CompositeTypes: Record<string, never>;
  };
};
