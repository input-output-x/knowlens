<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { Star, Save, ChevronRight, ListTree, X } from "lucide-vue-next";
import Canvas from "../components/Canvas.vue";
import { useLibrary } from "../stores/library";
import { api } from "../api";
import type { Entry, Kind } from "../types";
import { t } from "../composables/ui";
const lib = useLibrary(),
  r = computed(() => lib.current!),
  g = computed(() => r.value.graph);
const selected = ref(""),
  question = ref(""),
  answer = ref(""),
  notice = ref(""),
  busy = ref(false),
  hidden = ref<string[]>([]),
  outline = ref(false),
  inspect = ref(false);
const node = computed(() => g.value.nodes.find((n) => n.id === selected.value));
const item = computed(
  () => node.value || g.value.edges.find((e) => e.id === selected.value),
);
function choose(id: string) {
  selected.value = id;
  answer.value = "";
  question.value = "";
  inspect.value = true;
  outline.value = false;
}
watch(
  () => r.value.id,
  () => {
    selected.value = g.value.nodes[0].id;
    hidden.value = [];
    answer.value = "";
    notice.value = "";
    inspect.value = false;
  },
  { immediate: true },
);
async function run(fn: () => Promise<void>) {
  busy.value = true;
  notice.value = "";
  try {
    await fn();
  } catch (e) {
    notice.value = String(e);
  } finally {
    busy.value = false;
  }
}
function save() {
  run(async () => {
    await lib.save();
    notice.value = t("已保存", "Saved");
  });
}
function expand() {
  run(async () => {
    await lib.save();
    lib.accept(
      await api<Entry>("graphs/expand", "POST", {
        graphId: r.value.id,
        targetId: selected.value,
      }),
    );
    hidden.value = [];
  });
}
watch(question, () => { answer.value = ""; });
function ask() {
  const asked = question.value;
  const targetId = selected.value;
  const graphId = r.value.id;
  run(async () => {
    await lib.save();
    const response = (
      await api<{ answer: string }>("graphs/explain", "POST", {
        graphId, targetId, question: asked,
      })
    ).answer;
    if (question.value === asked && selected.value === targetId && r.value.id === graphId) answer.value = response;
  });
}
const related = computed(() =>
  g.value.edges
    .filter((e) => e.source === selected.value || e.target === selected.value)
    .map(
      (e) =>
        g.value.nodes.find(
          (n) => n.id === (e.source === selected.value ? e.target : e.source),
        )!,
    ),
);
function collapse() {
  const seen = new Set([selected.value]);
  const queue = [selected.value];
  while (queue.length) {
    const id = queue.pop();
    for (const e of g.value.edges)
      if (e.source === id && !seen.has(e.target)) {
        seen.add(e.target);
        queue.push(e.target);
      }
  }
  seen.delete(selected.value);
  hidden.value = [...seen];
}
function layout() {
  g.value.nodes.forEach((n) => delete n.position);
}
function mode(k: Kind) {
  layout();
  g.value.diagramType = k;
}
</script>
<template>
  <section class="explore">
    <div class="exploreHead">
      <div>
        <small
          >{{ r.mode.toUpperCase() }} · {{ t("未经核验", "Unverified") }}</small
        >
        <h2>{{ g.title }}</h2>
      </div>
      <button
        @click="
          r.favorite = !r.favorite;
          save();
        "
        :aria-label="t('收藏', 'Favorite')"
      >
        <Star :fill="r.favorite ? 'currentColor' : 'none'" /></button
      ><button class="primary" @click="save" :disabled="busy">
        <Save />{{ t("保存", "Save") }}
      </button>
    </div>
    <div class="modes">
      <button @click="outline = !outline">
        <ListTree />{{ t("目录", "Outline") }}</button
      ><button
        v-for="(name, k) in {
          hierarchy: t('层级', 'Hierarchy'),
          relation: t('关系', 'Relations'),
          timeline: t('时间轴', 'Timeline'),
        }"
        :class="{ active: g.diagramType === k }"
        @click="mode(k)"
      >
        {{ name }}
      </button>
    </div>
    <div class="work">
      <aside v-if="outline" class="outline">
        <h3>{{ t("知识目录", "Outline") }}</h3>
        <button v-for="n in g.nodes" @click="choose(n.id)">
          {{ n.label }}
        </button>
      </aside>
      <Canvas
        :graph="g"
        :hidden="hidden"
        @select="choose"
        @layout="layout"
        @move="
          (id, pos) => {
            g.nodes.find((n) => n.id === id)!.position = pos;
          }
        "
      />
      <aside v-if="item" class="detail" :class="{ opened: inspect }">
        <button class="close" @click="inspect = false"><X /></button
        ><small>{{ t("知识详情", "Inspector") }}</small>
        <h2>{{ item.label }}</h2>
        <p>{{ node?.description || item.label }}</p>
        <small v-if="item.timeRange">{{ item.timeRange }}</small>
        <p v-if="item.uncertain">{{ t("存在不确定性", "Uncertain") }}</p>
        <label
          >{{ t("编辑名称", "Edit label") }}<input v-model="item.label"
        /></label>
        <div v-if="node">
          <h3>{{ t("相关知识", "Related concepts") }}</h3>
          <button v-for="n in related" @click="choose(n.id)">
            {{ n.label }}<ChevronRight /></button
          ><button v-if="node.expandable" @click="expand" :disabled="busy">
            {{ t("展开节点", "Expand node") }}</button
          ><button @click="hidden.length ? (hidden = []) : collapse()">
            {{
              hidden.length
                ? t("显示全部", "Show all")
                : t("折叠分支", "Collapse branch")
            }}
          </button>
        </div>
        <h3>{{ t("资料来源", "Sources") }}</h3>
        <small v-if="!item.sourceIds.length">{{
          t("暂无引用来源", "No cited sources")
        }}</small
        ><a
          v-for="s in g.sources.filter((s) => item?.sourceIds.includes(s.id))"
          :href="s.url"
          target="_blank"
          rel="noopener"
          >{{ s.title }}</a
        >
        <h3>{{ t("继续追问", "Ask a follow-up") }}</h3>
        <form @submit.prevent="ask">
          <input
            v-model="question"
            :placeholder="t('想了解什么？', 'What would you like to know?')"
          /><button :disabled="busy">{{ t("获取解释", "Explain") }}</button>
        </form>
        <p>{{ answer }}</p>
      </aside>
    </div>
    <p role="status" v-if="notice">{{ notice }}</p>
  </section>
</template>
