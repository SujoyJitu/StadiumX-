import type { Stand } from "@/types/stadium";

// Section focus points follow StadiumModel's current bowl: end stands lie on Z,
// while the long stands lie on X. These are camera targets, not seat inventory.
export const stadiumStands: Stand[] = [
  {
    id: "North",
    name: "North Stand",
    sections: [
      { id: "north-west", standId: "North", name: "North West", rows: [], cameraFocus: { position: [-9.5, 14, -4], target: [-9.5, 5, -20.2] } },
      { id: "north-centre", standId: "North", name: "North Centre", rows: [], cameraFocus: { position: [0.5, 14, -4], target: [0.5, 5, -20.2] } },
      { id: "north-east", standId: "North", name: "North East", rows: [], cameraFocus: { position: [9, 14, -4], target: [9, 5, -20.2] } },
    ],
  },
  {
    id: "South",
    name: "South Stand",
    sections: [
      { id: "south-west", standId: "South", name: "South West", rows: [], cameraFocus: { position: [-9.5, 14, 4], target: [-9.5, 5, 20.2] } },
      { id: "south-centre", standId: "South", name: "South Centre", rows: [], cameraFocus: { position: [0.5, 14, 4], target: [0.5, 5, 20.2] } },
      { id: "south-east", standId: "South", name: "South East", rows: [], cameraFocus: { position: [9, 14, 4], target: [9, 5, 20.2] } },
    ],
  },
  {
    id: "East",
    name: "East Stand",
    sections: [
      { id: "east-north", standId: "East", name: "East North", rows: [], cameraFocus: { position: [4, 14, -17], target: [20.2, 5, -17] } },
      { id: "east-centre", standId: "East", name: "East Centre", rows: [], cameraFocus: { position: [4, 14, 0], target: [20.2, 5, 0] } },
      { id: "east-south", standId: "East", name: "East South", rows: [], cameraFocus: { position: [4, 14, 16.4], target: [20.2, 5, 16.4] } },
    ],
  },
  {
    id: "West",
    name: "West Stand",
    sections: [
      { id: "west-north", standId: "West", name: "West North", rows: [], cameraFocus: { position: [-4, 14, -17], target: [-20.2, 5, -17] } },
      { id: "west-centre", standId: "West", name: "West Centre", rows: [], cameraFocus: { position: [-4, 14, 0], target: [-20.2, 5, 0] } },
      { id: "west-south", standId: "West", name: "West South", rows: [], cameraFocus: { position: [-4, 14, 16.4], target: [-20.2, 5, 16.4] } },
    ],
  },
];
