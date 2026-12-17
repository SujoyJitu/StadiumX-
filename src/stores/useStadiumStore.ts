import { create } from "zustand";
import type { Seat } from "@/types/stadium";

type StadiumSelectionState = {
  selectedStandId: string | null;
  selectedSectionId: string | null;
  selectedSeatId: string | null;
  selectStand: (standId: string | null) => void;
  selectSection: (sectionId: string | null) => void;
  selectSeat: (seat: Pick<Seat, "id" | "status"> | null) => void;
  clearSeatSelection: () => void;
  clearSelection: () => void;
};

const initialSelection = {
  selectedStandId: null,
  selectedSectionId: null,
  selectedSeatId: null,
};

export const useStadiumStore = create<StadiumSelectionState>((set) => ({
  ...initialSelection,
  selectStand: (standId) =>
    set((state) =>
      state.selectedStandId === standId
        ? state
        : {
            selectedStandId: standId,
            selectedSectionId: null,
            selectedSeatId: null,
          },
    ),
  selectSection: (sectionId) =>
    set((state) =>
      state.selectedSectionId === sectionId
        ? state
        : { selectedSectionId: sectionId, selectedSeatId: null },
    ),
  selectSeat: (seat) => {
    if (!seat || seat.status === "unavailable") return;
    set({ selectedSeatId: seat.id });
  },
  clearSeatSelection: () => set({ selectedSeatId: null }),
  clearSelection: () => set(initialSelection),
}));
