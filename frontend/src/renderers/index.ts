import ELK from "elkjs/lib/elk.bundled.js";
import type { Graph, Kind } from "../types";
const elk = new ELK();
interface Renderer {
  layout(g: Graph): Promise<Map<string, { x: number; y: number }>>;
}
function layered(direction: string, algorithm = "layered"): Renderer {
  return {
    async layout(g) {
      const result = await elk.layout({
        id: "graph",
        layoutOptions: {
          "elk.algorithm": algorithm,
          "elk.direction": direction,
          "elk.spacing.nodeNode": "48",
          "elk.layered.spacing.nodeNodeBetweenLayers": "86",
        },
        children: g.nodes.map((n) => ({ id: n.id, width: 164, height: 56 })),
        edges: g.edges.map((e) => ({
          id: e.id,
          sources: [e.source],
          targets: [e.target],
        })),
      });
      return new Map(result.children!.map((n) => [n.id, { x: n.x!, y: n.y! }]));
    },
  };
}
export const renderers: Record<Kind, Renderer> = {
  hierarchy: layered("DOWN"),
  relation: layered("RIGHT"),
  timeline: {
    async layout(g) {
      return new Map(g.nodes.map((n, i) => [n.id, { x: i * 230, y: 0 }]));
    },
  },
};
