<script setup lang="ts">
import { ref, shallowRef, watch, nextTick } from "vue";
import {
  VueFlow,
  useVueFlow,
  Position,
  MarkerType,
  type Node,
  type Edge,
} from "@vue-flow/core";
import "@vue-flow/core/dist/style.css";
import "@vue-flow/core/dist/theme-default.css";
import { Plus, Minus, Scan, Maximize, LayoutGrid } from "lucide-vue-next";
import type { Graph, Entity } from "../types";
import { renderers } from "../renderers";
import { t } from "../composables/ui";
const p = defineProps<{ graph: Graph; hidden: string[] }>();
const emit = defineEmits<{
  select: [string];
  move: [string, { x: number; y: number }];
  layout: [];
}>();
const ns = shallowRef<Node[]>([]),
  es = shallowRef<Edge[]>([]),
  box = ref<HTMLElement>();
const { fitView, zoomIn, zoomOut } = useVueFlow();
let version = 0;
async function draw() {
  const token = ++version,
    g = p.graph,
    pos = await renderers[g.diagramType].layout(g);
  if (token !== version) return;
  const visible = g.nodes.filter((n) => !p.hidden.includes(n.id));
  const horizontal = g.diagramType !== "hierarchy";
  ns.value = visible.map((n: Entity) => ({
    id: n.id,
    label: n.label,
    position: n.position || pos.get(n.id)!,
    class: "entity " + n.type,
    sourcePosition: horizontal ? Position.Right : Position.Bottom,
    targetPosition: horizontal ? Position.Left : Position.Top,
  }));
  es.value = g.edges
    .filter((e) => !p.hidden.includes(e.source) && !p.hidden.includes(e.target))
    .map((e) => ({
      ...e,
      type: "smoothstep",
      markerEnd: MarkerType.ArrowClosed,
    }));
  await nextTick();
  requestAnimationFrame(() => fitView({ padding: 0.18, maxZoom: 1.15 }));
}
watch(
  () => [
    p.graph,
    p.graph.diagramType,
    p.hidden,
    p.graph.nodes.map((n) => n.label),
  ],
  draw,
  { immediate: true },
);
</script>
<template>
  <div ref="box" class="canvas">
    <VueFlow
      v-model:nodes="ns"
      v-model:edges="es"
      :nodes-connectable="false"
      :min-zoom="0.08"
      @node-click="emit('select', $event.node.id)"
      @edge-click="emit('select', $event.edge.id)"
      @node-drag-stop="emit('move', $event.node.id, $event.node.position)"
    />
    <div class="canvasTools">
      <button :title="t('放大', 'Zoom in')" @click="zoomIn()"><Plus /></button
      ><button :title="t('缩小', 'Zoom out')" @click="zoomOut()">
        <Minus /></button
      ><button :title="t('适应画布', 'Fit graph')" @click="fitView()">
        <Scan /></button
      ><button
        :title="t('自动布局', 'Auto layout')"
        @click="
          emit('layout');
          draw();
        "
      >
        <LayoutGrid /></button
      ><button
        :title="t('全屏', 'Fullscreen')"
        @click="box?.requestFullscreen?.()"
      >
        <Maximize />
      </button>
    </div>
  </div>
</template>
