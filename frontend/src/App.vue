<script setup lang="ts">
import { ref, computed, onMounted, defineAsyncComponent } from "vue";
import {
  Aperture,
  Compass,
  LibraryBig,
  History,
  Sun,
  Moon,
  Languages,
  PanelLeftClose,
  PanelLeftOpen,
  ArrowUpRight,
  ArrowRight,
  Network,
  Landmark,
  Cpu,
  ChartNoAxesCombined,
  BookOpen,
  GitFork,
  Hourglass,
  Menu,
  X,
  Search,
  Star,
  Trash2,
} from "lucide-vue-next";
const Explore = defineAsyncComponent(() => import("./views/Explore.vue"));
import Atlas from "./components/Atlas.vue";
import { api } from "./api";
import type { Entry } from "./types";
import { useLibrary } from "./stores/library";
import { t, dark, en } from "./composables/ui";
const lib = useLibrary(),
  page = ref("home"),
  q = ref(""),
  busy = ref(false),
  error = ref(""),
  drawer = ref(false),
  compact = ref(false),
  status = ref(""),
  filter = ref(""),
  favorites = ref(false),
  domain = ref("all");
const topics = [
  [
    "历史",
    "History",
    "唐代三省六部制",
    "Tang administration",
    "解析三省六部的分工与协作",
    "Explore the imperial administration",
    Landmark,
    "clay",
  ],
  [
    "科技",
    "Technology",
    "Transformer 的运行原理",
    "Inside a Transformer",
    "沿着数据流理解注意力机制",
    "Trace the flow of attention",
    Cpu,
    "violet",
  ],
  [
    "金融",
    "Finance",
    "美联储的组织架构",
    "The Federal Reserve",
    "探索美国中央银行的决策体系",
    "Map the central banking system",
    ChartNoAxesCombined,
    "sage",
  ],
  [
    "政治制度",
    "Institutions",
    "皇权与相权的演变",
    "Imperial power over time",
    "纵览中国古代权力结构的变迁",
    "Follow institutional change",
    Hourglass,
    "gold",
  ],
  [
    "商业",
    "Business",
    "公司的股权结构",
    "Company ownership",
    "读懂股东、持股比例与控制权",
    "Understand shares and control",
    GitFork,
    "blue",
  ],
  [
    "哲学",
    "Philosophy",
    "哲学中的知识论",
    "What is knowledge?",
    "梳理信念、真理与证成的关系",
    "Connect belief, truth and justification",
    BookOpen,
    "rose",
  ],
] as const;
const shown = computed(() =>
  lib.items.filter(
    (i) =>
      (!favorites.value || i.favorite) &&
      (i.graph.title + i.question + i.category)
        .toLowerCase()
        .includes(filter.value.toLowerCase()),
  ),
);
async function run(fn: () => Promise<void>) {
  busy.value = true;
  error.value = "";
  try {
    await fn();
  } catch (e) {
    error.value = String(e);
  } finally {
    busy.value = false;
  }
}
function nav(v: string) {
  page.value = v;
  drawer.value = false;
  error.value = "";
}
function open(i: Entry) {
  lib.select(i);
  nav("explore");
}
function generate(s: string) {
  if (!s.trim() || busy.value) return;
  run(async () => {
    lib.accept(
      await api<Entry>("graphs/generate", "POST", { question: s.trim() }),
    );
    nav("explore");
  });
}
async function remove(i: Entry) {
  if (confirm(t("删除这张图谱？", "Delete this graph?")))
    await run(async () => {
      await api("graphs/" + i.id, "DELETE");
      await lib.load();
    });
}
onMounted(() =>
  run(async () => {
    status.value = (await api<{ mode: string }>("health")).mode;
    await lib.load();
  }),
);
</script>
<template>
  <div class="shell" :class="{ compact }">
    <div v-if="drawer" class="scrim" @click="drawer = false"></div>
    <aside class="rail" :class="{ show: drawer }">
      <div class="brand">
        <span class="logo"><Aperture /></span><strong>KnowLens</strong
        ><button class="mobile" @click="drawer = false"><X /></button>
      </div>
      <div class="railBody">
        <small>{{ t("工作空间", "WORKSPACE") }}</small
        ><button
          :class="{ active: page === 'home' || page === 'explore' }"
          @click="nav('home')"
        >
          <Compass />{{ t("探索首页", "Discover") }}</button
        ><button
          :class="{ active: page === 'library' }"
          @click="
            favorites = false;
            nav('library');
          "
        >
          <LibraryBig />{{ t("个人知识库", "Knowledge library") }}
        </button>
        <div class="recentTitle">
          <History />{{ t("最近探索", "Recent explorations") }}
        </div>
        <button
          v-for="i in lib.items.slice(0, 6)"
          class="recent"
          @click="open(i)"
        >
          {{ i.graph.title }}</button
        ><small v-if="!lib.items.length">{{
          t("还没有探索记录", "No explorations yet")
        }}</small>
      </div>
      <div class="railFoot">
        <span class="statusDot"></span
        >{{
          status === "mock"
            ? t("Mock 演示模式", "Mock demo mode")
            : status === "live"
              ? t("AI 模型模式", "Live AI mode")
              : t("连接服务", "Connecting")
        }}
      </div>
    </aside>
    <main>
      <header>
        <button
          class="desktop"
          @click="compact = !compact"
          aria-label="Sidebar"
        >
          <component :is="compact ? PanelLeftOpen : PanelLeftClose" /></button
        ><button class="mobile" @click="drawer = true" aria-label="Menu">
          <Menu /></button
        ><span class="sep">/</span
        ><span>{{
          page === "library"
            ? t("个人知识库", "Knowledge library")
            : page === "explore"
              ? t("知识图谱", "Knowledge graph")
              : t("探索首页", "Discover")
        }}</span>
        <div class="tools">
          <button @click="en = !en" aria-label="Change language">
            <Languages /></button
          ><button @click="dark = !dark" aria-label="Toggle theme">
            <component :is="dark ? Sun : Moon" />
          </button>
        </div>
      </header>
      <div v-if="error" role="alert" class="alert">{{ error }}</div>
      <Explore v-if="page === 'explore' && lib.current" />
      <div v-else class="content">
        <template v-if="page === 'home'"
          ><section class="hero">
            <Atlas />
            <div class="heroText">
              <div class="eyebrow"><Network /> KNOWLENS ATLAS</div>
              <h1>{{ t("万物图解", "Knowledge atlas") }}</h1>
              <p>
                {{
                  t("让复杂的世界，一目了然。", "See a complex world clearly.")
                }}
              </p>
            </div>
            <form class="searchBox" @submit.prevent="generate(q)">
              <Search /><input
                required
                maxlength="2000"
                v-model="q"
                :placeholder="
                  t(
                    '输入你的问题，探索知识之间的联系…',
                    'Ask a question and explore the connections…',
                  )
                "
              /><button :disabled="busy">
                {{ busy ? t("处理中", "Working") : t("生成图谱", "Generate")
                }}<ArrowRight />
              </button>
            </form>
          </section>
          <div class="sectionTitle">
            <div>
              <small>TOPIC EXPLORER</small>
              <h2>{{ t("推荐知识主题", "Explore topics") }}</h2>
            </div>
            <select
              v-model="domain"
              :aria-label="t('主题分类', 'Topic category')"
            >
              <option value="all">{{ t("全部领域", "All domains") }}</option>
              <option v-for="a in topics" :value="a[0]">
                {{ t(a[0], a[1]) }}
              </option>
            </select>
          </div>
          <div class="cards">
            <button
              v-for="a in topics.filter(
                (x) => domain === 'all' || domain === x[0],
              )"
              :disabled="busy"
              class="topic"
              @click="generate(t(a[2], a[3]))"
            >
              <div class="cardTop">
                <span class="tile" :class="a[7]"><component :is="a[6]" /></span
                ><small>{{ t(a[0], a[1]) }}</small
                ><ArrowUpRight class="corner" />
              </div>
              <h3>{{ t(a[2], a[3]) }}</h3>
              <p>{{ t(a[4], a[5]) }}</p>
            </button>
          </div></template
        ><template v-else
          ><small>KNOWLEDGE LIBRARY</small>
          <h1>{{ t("个人知识库", "Knowledge library") }}</h1>
          <div class="filters">
            <input
              v-model="filter"
              :placeholder="
                t(
                  '搜索问题、图谱或分类',
                  'Search questions, graphs or categories',
                )
              "
            /><button
              :class="{ active: favorites }"
              @click="favorites = !favorites"
            >
              <Star />{{ t("收藏", "Favorites") }}
            </button>
          </div>
          <p v-if="!shown.length">
            {{ t("暂无符合条件的图谱", "No matching graphs") }}
          </p>
          <article v-for="i in shown" class="entry">
            <button @click="open(i)">
              <Network /><strong>{{ i.graph.title }}</strong
              ><small>{{ i.mode.toUpperCase() }}</small></button
            ><input
              v-model="i.category"
              maxlength="100"
              :placeholder="t('添加分类', 'Category')"
              @change="
                run(async () => {
                  await api('graphs/' + i.id, 'PUT', i);
                })
              "
            /><button @click="remove(i)" aria-label="Delete">
              <Trash2 />
            </button></article
        ></template>
      </div>
    </main>
  </div>
</template>
