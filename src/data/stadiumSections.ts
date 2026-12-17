import type { Stand } from "@/types/stadium";

// Section focus points follow StadiumModel's current bowl: end stands lie on Z,
// while the long stands lie on X. These are camera targets, not seat inventory.
export const stadiumStands: Stand[] = [
  {
    id: "North",
    name: "North Stand",
    sections: [
      { id: "north-west", standId: "North", name: "North West", rows: [], cameraFocus: { position: [-18, 17, -44], target: [-8, 6, -20] } },
      { id: "north-centre", standId: "North", name: "North Centre", rows: [], cameraFocus: { position: [0, 17, -46], target: [0, 6, -20] } },
      { id: "north-east", standId: "North", name: "North East", rows: [], cameraFocus: { position: [18, 17, -44], target: [8, 6, -20] } },
    ],
  },
  {
    id: "South",
    name: "South Stand",
    sections: [
      { id: "south-west", standId: "South", name: "South West", rows: [], cameraFocus: { position: [-18, 17, 44], target: [-8, 6, 20] } },
      { id: "south-centre", standId: "South", name: "South Centre", rows: [], cameraFocus: { position: [0, 17, 46], target: [0, 6, 20] } },
      { id: "south-east", standId: "South", name: "South East", rows: [], cameraFocus: { position: [18, 17, 44], target: [8, 6, 20] } },
    ],
  },
  {
    id: "East",
    name: "East Stand",
    sections: [
      { id: "east-north", standId: "East", name: "East North", rows: [], cameraFocus: { position: [46, 17, -18], target: [20, 6, -8] } },
      { id: "east-centre", standId: "East", name: "East Centre", rows: [], cameraFocus: { position: [46, 17, 0], target: [20, 6, 0] } },
      { id: "east-south", standId: "East", name: "East South", rows: [], cameraFocus: { position: [46, 17, 18], target: [20, 6, 8] } },
    ],
  },
  {
    id: "West",
    name: "West Stand",
    sections: [
      { id: "west-north", standId: "West", name: "West North", rows: [], cameraFocus: { position: [-46, 17, -18], target: [-20, 6, -8] } },
      { id: "west-centre", standId: "West", name: "West Centre", rows: [], cameraFocus: { position: [-46, 17, 0], target: [-20, 6, 0] } },
      { id: "west-south", standId: "West", name: "West South", rows: [], cameraFocus: { position: [-46, 17, 18], target: [-20, 6, 8] } },
    ],
  },
];
