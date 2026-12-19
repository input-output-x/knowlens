export type Kind = "hierarchy" | "relation" | "timeline";
interface Evidence {
  sourceIds: string[];
  timeRange?: string;
  uncertain: boolean;
}
export interface Entity extends Evidence {
  id: string;
  label: string;
  type: string;
  description: string;
  expandable: boolean;
  position?: { x: number; y: number };
}
export interface Link extends Evidence {
  id: string;
  source: string;
  target: string;
  label: string;
  type: string;
}
export interface Graph {
  title: string;
  description: string;
  diagramType: Kind;
  nodes: Entity[];
  edges: Link[];
  sources: { id: string; title: string; url: string }[];
  suggestedQuestions: string[];
  verificationStatus: string;
}
export interface Entry {
  id: string;
  question: string;
  mode: string;
  favorite: boolean;
  category: string;
  created: string;
  graph: Graph;
}
