"use client";
import React, { useState as useValue, useEffect, useRef } from "react";
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
} from "@tanstack/react-query";
import {
  ShieldHalf,
  LayoutGrid,
  Sparkles,
  FileText,
  ShieldCheck,
  TriangleAlert,
  Share2,
  Workflow,
  FlaskConical,
  CircleCheckBig,
  ChartNoAxesCombined,
  Activity,
  ScrollText,
  Settings,
  Search,
  Bell,
  Plus,
  Zap,
  ListFilter,
  Check,
  ArrowRight,
  X,
  Menu,
  Moon,
  Sun,
  ChevronsUpDown,
  PanelLeft,
  UploadCloud,
  ChevronRight,
  LogOut,
  LoaderCircle,
  Send,
  Download,
  Copy,
} from "lucide-react";
import { ReactFlow, Background, Controls, Position } from "@xyflow/react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import { useForm } from "react-hook-form";
import { z } from "zod";
type Row = Record<string, any>;
const pages = [
  "Overview",
  "AI Workspace",
  "Documents",
  "Compliance Analysis",
  "Risk Register",
  "Knowledge Graph",
  "Agent Workflows",
  "Evaluation Lab",
  "Review Queue",
  "Reports",
  "Observability",
  "Audit Logs",
  "Settings",
];
const views = pages.map(name => name.toLowerCase().split(" ").join("-"));
const icons = [
  LayoutGrid,
  Sparkles,
  FileText,
  ShieldCheck,
  TriangleAlert,
  Share2,
  Workflow,
  FlaskConical,
  CircleCheckBig,
  ChartNoAxesCombined,
  Activity,
  ScrollText,
  Settings,
];
const levels = ["Critical", "High", "Medium", "Low"],
  colors = ["#941c24", "#c42e2b", "#c27114", "#12786f"];
export default function App() {
  const [client] = useValue(() => new QueryClient());
  return (
    <QueryClientProvider client={client}>
      <Dashboard />
    </QueryClientProvider>
  );
}
class TemporaryStateError extends Error {}

async function api(path: string, data?: any) {
  const form = data instanceof FormData;
  const r = await fetch("/api/" + path, {
    signal: path === "state" ? AbortSignal.timeout(45000) : undefined,
    method: data ? "POST" : "GET",
    headers: {
      "X-Aegis": "1",
      ...(!form ? { "Content-Type": "application/json" } : {}),
    },
    body: data ? (form ? data : JSON.stringify(data)) : undefined,
  });
  if (r.status === 401 && path === "state") return null;
  if (path === "state" && [502, 503, 504].includes(r.status)) {
    throw new TemporaryStateError("Workspace temporarily unavailable");
  }
  if (!r.ok) {
    const msg = (await r.json().catch(() => ({}))).detail;
    throw Error(
      typeof msg === "string" ? msg : "Request failed (" + r.status + ")",
    );
  }
  return r.json();
}
function level(r: Row) {
  let n = r.override || r.score;
  return n >= 17 ? 0 : n >= 10 ? 1 : n >= 5 ? 2 : 3;
}
const pending = (r: Row) =>
  ["Pending review", "Needs clarification"].includes(r.status);
const stamp = (v: number) => new Date(v * 1000).toLocaleString();
function download(data: any, name: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
  );
  a.download = name + ".json";
  a.click();
  URL.revokeObjectURL(a.href);
}
function Select({
  list,
  value,
  set,
  label,
}: {
  list: any[];
  value: any;
  set: (s: string) => void;
  label: string;
}) {
  return (
    <select
      aria-label={label}
      value={value}
      onChange={(e) => set(e.target.value)}
    >
      {list.map((x) => (
        <option key={x.id ?? x} value={x.id ?? x}>
          {x.title ?? x.name ?? x}
        </option>
      ))}
    </select>
  );
}
function Dashboard() {
  const [page, go] = useValue(0),
    [modal, show] = useValue(""),
    [dark, theme] = useValue(false),
    [mobile, open] = useValue(false),
    [mini, collapse] = useValue(false),
    [busy, wait] = useValue(""),
    [msg, say] = useValue(""),
    [tab, choose] = useValue(0),
    [filter, filterBy] = useValue("All severities"),
    [query, search] = useValue(""),
    [kind, type] = useValue("Contract"),
    [selected, pick] = useValue<Row>({}),
    [refDoc, policy] = useValue(""),
    [target, contract] = useValue(""),
    [category, topic] = useValue("All categories"),
    [model, setModel] = useValue("Extractive"),
    [mode, setMode] = useValue("Reranked"),
    [ids, scope] = useValue<string[]>([]),
    [question, ask] = useValue(""),
    [chat, focus] = useValue(0),
    [follow, reply] = useValue(false),
    [limit, topK] = useValue("4"),
    [findSource, sourceSearch] = useValue(""),
    [sort, order] = useValue("Latest"),
    [login, sign] = useValue("login"),
    [results, setResults] = useValue<Row[]>([]),
    [docType, setType] = useValue("All types"),
    [offset, move] = useValue(0);
  const [graphPage,setGraphPage]=useValue(0);
  const [batchIds,selectBatch]=useValue<string[]>([]);
  const [batchRef,selectRef]=useValue("");
  const [batchTopic,selectTopic]=useValue("");
  const [privateUpload,setPrivateUpload]=useValue(false);
  const [recoveryCode,setRecoveryCode]=useValue("");
  const { register, handleSubmit } = useForm({shouldUnregister:true});
  const file = useRef<HTMLInputElement>(null);
  const {
    data: s,
    error,
    refetch,
  } = useQuery({
    queryKey: ["state"],
    queryFn: async () => {
      let d = await api("state");
      if (!d && process.env.NEXT_PUBLIC_CLOUD !== "1" && !localStorage.getItem("visited")) {
        localStorage.setItem("visited", "1");
        try {
          await api("auth/demo", {});
          d = await api("state");
        } catch {}
      }
      return d;
    },
    // Retry only the read-only session check, never account or demo creation.
    retry: (attempt, err) =>
      attempt < 2 && (err instanceof TemporaryStateError ||
        err instanceof TypeError || err.name === "TimeoutError"),
    retryDelay: (attempt) => 1500 * (attempt + 1),
    refetchOnWindowFocus: false,
  });
  const jobsQuery=useQuery({
    queryKey:["jobs",s?.user?.w,s?.user?.u],
    enabled: !!s?.user?.u,
    queryFn: async()=> await api("jobs") as Row[],
    refetchInterval:(q)=> q.state.data?.some((j:Row)=>!["Cancelled","Ready","Failed"].includes(j.state))?950:false,
    retry:1,
  });
  const jobs=jobsQuery.data||[];
  const completed=jobs.filter((j:Row)=>["Ready","Failed","Cancelled"].includes(j.state)).map((j:Row)=>j.id).join(",");
  useEffect(()=>{if(completed) void refetch()},[completed,refetch]);
  const initialized = useRef(false);
  useEffect(() => {
    if (s && !initialized.current) {
      initialized.current = true;
      if(s.models?.includes("Cloudflare")){
        setModel("Cloudflare");
        setMode("Agentic");
      } else if(s.models?.includes("Ollama")){
        setModel("Ollama");
        setMode("Agentic");
      }
    }
  },[s]);
  useEffect(() => {
    function restoreView() {
      const view = new URL(window.location.href).searchParams.get("view");
      changeView(Math.max(0, views.indexOf(view || "")));
    }
    restoreView();
    window.addEventListener("popstate", restoreView);
    return () => window.removeEventListener("popstate", restoreView);
  }, []);

  function nav(i: number) {
    if (i !== page) {
      const url = new URL(window.location.href);
      if (i === 0) url.searchParams.delete("view");
      else url.searchParams.set("view", views[i]);
      window.history.pushState(null, "", url);
    }
    changeView(i);
  }

  function changeView(i: number) {
    reply(false);
    go(i);
    open(false);
    show("");
    search("");
    move(0);
    filterBy("All severities");
    topic("All categories");
  }
  const launcher = useRef<HTMLElement | null>(null);
  useEffect(()=>{
    if (!modal) {
      launcher.current?.focus({preventScroll:true});
      launcher.current=null;
      return;
    }
    const panel=document.querySelector<HTMLElement>('[role="dialog"]');
    if(!panel)return;
    if(!panel.contains(document.activeElement))panel.focus({preventScroll:true});
    function trap(e: KeyboardEvent){
      if(e.key!=="Tab" || !panel)return;
      const nodes=Array.from(panel.querySelectorAll<HTMLElement>('button,input,select,textarea,a[href],summary,[tabindex="0"]')).filter(el=>el.offsetWidth&&!el.matches(":disabled"));
      const first=nodes[0],last=nodes[nodes.length-1];
      if(!first){e.preventDefault();return}
      if(document.activeElement===panel || !panel.contains(document.activeElement) || document.activeElement===(e.shiftKey?first:last)){
        e.preventDefault();(e.shiftKey?last:first).focus();
      }
    }
    document.addEventListener("keydown",trap);
    return ()=>document.removeEventListener("keydown",trap);
  },[modal]);
  function dialog(name: string, r: Row = {}) {
    if(!modal) launcher.current=document.activeElement as HTMLElement;
    show(name);
    pick(r);
    search("");
  }
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        dialog("Search");
      }
      if (e.key === "Escape") {
        show("");
        open(false);
      }
    };
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  }, []);
  useEffect(() => {
    if (msg) {
      let t = setTimeout(() => say(""), 4500);
      return () => clearTimeout(t);
    }
  }, [msg]);
  async function task(label: string, fn: () => Promise<any>, close = true) {
    wait(label);
    try {
      const out = await fn();
      if (close) show("");
      await refetch();
      if (out?.message) say(out.message);
      return out;
    } catch (e: any) {
      say(e.message);
    } finally {
      wait("");
    }
  }
  function action(key: string, data: Row = {}) {
    return task("Saving changes", async () => {
      let out = await api("do/" + key, data);
      if (["switch", "new"].includes(key)) location.reload();
      return out;
    });
  }
  const toast = (
    <>
      {busy && (
        <div className="veil">
          <div className="toast">
            <LoaderCircle className="spin" />
            {busy}
          </div>
        </div>
      )}
      {msg && (
        <div role="status" className="toast" onClick={() => say("")}>
          {msg}
        </div>
      )}
    </>
  );
  const logo = (
    <div className="logo">
      <span>
        <ShieldHalf size={25} />
      </span>
      <div>
        <strong>AegisAI</strong>
        <small>Compliance & Risk Intelligence</small>
      </div>
    </div>
  );
  if (!s)
    return (
      <div className="canvas center">
        <section className="glass login">
          {logo}
          {s === undefined ? (
            <p>
              {error ? (
                <button onClick={() => refetch()}>Retry connection</button>
              ) : (
                "Opening workspace… The cloud server may take a minute to wake up."
              )}
            </p>
          ) : (
            <form
              onSubmit={handleSubmit((d) =>
                task("Opening workspace", () => api("auth/" + login, d)),
              )}
            >
              {process.env.NEXT_PUBLIC_CLOUD === "1" && <p>Use fictional files only. Supabase stores documents. Cloudflare processes passages and questions for search and AI answers.</p>}
              <h2>{login === "login" ? "Sign in" : login==="recover"?"Reset password":"Create account"}</h2>
              {login === "register" && (
                <input {...register("name")} placeholder="Full name" required />
              )}
              <input
                {...register("email")}
                type="email"
                placeholder="Email address"
                required
              />
              {login==="recover"&&<input {...register("code")} type="password" placeholder="One-time recovery code" required />}
              <input
                {...register("password")}
                type="password"
                minLength={10}
                placeholder={login==="recover"?"New password · 10+ characters":"Password · 10+ characters"}
                required
              />
              <button className="primary">Continue</button>
              {login==="login"&&<button type="button" onClick={()=>sign("recover")}>Use recovery code</button>}
              <button
                type="button"
                onClick={() => sign(login === "login" ? "register" : "login")}
              >
                {login === "login" ? "Create account" : "Sign in"}
              </button>
              <button
                type="button"
                onClick={() =>
                  task("Indexing synthetic documents", () =>
                    api("auth/demo", {}),
                  )
                }
              >
                Explore a private demo
              </button>
            </form>
          )}
        </section>
        {toast}
      </div>
    );
  const u = s.user,
    docs: Row[] = s.docs,
    all: Row[] = s.findings,
    chats: Row[] = s.chats,
    events: Row[] = s.events,
    admin = u.role === "Admin",
    write = u.role !== "Reviewer",
    review = u.role !== "Analyst";
  const doc = (id: string) => docs.find((d) => d.id === id),
    title = (id: string) => doc(id)?.title;
  const risks = all.filter((r) => r.classification !== "Consistent"),
    queue = risks.filter(pending);
  const visible = (r: Row) =>
    (filter === "All severities" || levels[level(r)] === filter) &&
    (category === "All categories" || r.category === category);
  const shown = risks.filter(visible),
    recent = all
      .filter(visible)
      .filter((r, i, a) => a.findIndex((x) => x.target === r.target) === i)
      .map(
        (r) =>
          all
            .filter((x) => visible(x) && x.target === r.target)
            .sort((a, b) => level(a) - level(b))[0],
      )
      .slice(0, 6);
  const total = docs.reduce((n, d) => n + d.rows.length, 0),
    high = shown.filter((r) => level(r) < 2).length;
  const severities = ["All severities", ...levels],
    categories = ["All categories", ...s.topics];
  const groups = (tab === 0 ? s.topics : levels)
    .map((name: string, i: number) => {
      let a = shown.filter((r) =>
        tab === 0 ? r.category === name : level(r) === i,
      );
      return {
        name,
        count: a.length,
        parts: levels.map((_, j) => a.filter((r) => level(r) === j).length),
      };
    })
    .sort((a: Row, b: Row) => (tab === 0 ? b.count - a.count : 0))
    .slice(0, 6);
  const max = Math.max(...groups.map((g: Row) => g.count), 1);
  const user = (
    <>
      <span className="avatar">
        {u.name
          .split(" ")
          .map((x: string) => x[0])
          .join("")
          .slice(0, 2)}
      </span>
      <span>
        {u.name}
        <small>{u.role}</small>
      </span>
    </>
  );
  const btnUpload = (
    <button onClick={() => dialog("Upload Document")}>
      <Plus />
      Upload Document
    </button>
  );
  const runButton = (
    <button
      onClick={() => {
        if (page !== 3) nav(3);
        else analyze();
      }}
    >
      <Zap />
      Run Analysis
    </button>
  );
  function analyze() {
    task("Comparing requirements", async () => {
      let result = await api("do/analyze", {
        id: refDoc || docs.at(-1)?.id,
        value: target || docs[0]?.id,
        extra: category === categories[0] ? "" : category,
      });
      return result;
    });
  }
  const filters = (
    <>
      <Select
        label="Severity"
        list={severities}
        set={filterBy}
        value={filter}
      />
      <Select label="Category" list={categories} set={topic} value={category} />
    </>
  );
  function view(r: Row) {
    dialog("Document viewer", r);
  }
  function citation(r: Row) {
    return (
      <button className="source" key={r.id} onClick={() => view(r)}>
        <b>
          {r.title} · {r.page ? "Page " + r.page : "Section " + r.section}
        </b>
        {r.text}
        {r.ocr && <small>OCR · confirm against the scanned page</small>}
      </button>
    );
  }
  function table(rows: Row[], compact = false) {
    return (
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Description</th>
              <th>{compact ? "Type" : "Category"}</th>
              <th>Finding</th>
              {!compact && <th>Classification</th>}
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id} onClick={() => dialog("Assessment details", r)}>
                <td>
                  <button className="link">{title(r.target)}</button>
                </td>
                <td>{compact ? doc(r.target)?.kind : r.category}</td>
                <td>
                  <b style={{ color: dark ? ["#ff9da4","#ffb7a0","#ffd38a","#91ecd9"][level(r)] : ["#861721","#9a201b","#884606","#075950"][level(r)] }}>
                    {r.override || r.score} {levels[level(r)]}
                  </b>
                </td>
                {!compact && <td>{r.classification}</td>}
                <td>
                  <span
                    className={
                      "pill " +
                      (["Approved", "Matched"].includes(r.status)
                        ? "green"
                        : r.status === "Rejected"
                          ? "red"
                          : "gold")
                    }
                  >
                    {r.status}
                  </span>
                  {!compact&&r.assignee&&<small>{r.assignee.name}</small>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!rows.length && <p className="empty">No matching assessments</p>}
      </div>
    );
  }
  const history = chats[chat],
    current = doc(selected.doc || selected.id);
  const stats = [
    [
      "Total Documents",
      docs.length,
      "Ready: " + docs.length,
      u.demo ? "Includes synthetic documents" : "Indexed in this workspace",
      2,
    ],
    ["Indexed Chunks", total, "Hybrid BM25", s.encoder + " · Vectors", 1],
    [
      "Potential Findings",
      shown.length,
      shown.filter((r) => !level(r)).length + " Critical",
      high + " high or critical",
      4,
    ],
    [
      "Pending Reviews",
      shown.filter(pending).length,
      shown.some(pending) ? "Action required" : "Up to date",
      shown.filter((r) => pending(r) && level(r) < 2).length + " high priority",
      8,
    ],
  ];
  const filtered = docs
    .filter(
      (d) =>
        (docType === "All types" || docType === d.kind) &&
        d.title.toLowerCase().includes(query.toLowerCase()),
    )
    .sort((a, b) => (sort === "Name" ? a.title.localeCompare(b.title) : 0));
  async function upload(files: FileList | null) {
    if (!files?.length) return;
    await task("Adding files to the queue", async () => {
      let errors = [];
      for (let f of Array.from(files)) {
        if (s.runtime?.cloud && f.size > 4194304) {
          errors.push(f.name + " · Cloud files must be 4 MB or smaller.");
          continue;
        }
        let data = new FormData();
        data.append("kind", kind);
        data.append("file", f);
        if(admin&&privateUpload)data.append("private","true");
        try {
          await api(admin&&privateUpload?"upload":"jobs/upload", data);
        } catch (e: any) {
          errors.push(f.name + " · " + e.message);
        }
      }
      await jobsQuery.refetch();
      return { message: errors.join(", ") || (admin&&privateUpload?"Admin-only files indexed":"Upload queued · Track progress in Documents") };
    });
  }
  const form =
    (fn: (d: any) => void) => (e: React.FormEvent<HTMLFormElement>) => {
      e.preventDefault();
      fn(Object.fromEntries(new FormData(e.currentTarget)));
    };
  const activeJobs=jobs.filter((j:Row)=>!["Ready","Failed","Cancelled"].includes(j.state));
  const reference=docs.find(d=>d.id===batchRef)?.id||docs.find(d=>d.kind==="Policy")?.id||docs.at(-1)?.id||"";
  const batchTargets=docs.filter(d=>d.id!==reference);
  const reviewPlan=batchTargets.map(d=>{
    const checks=all.filter(r=>r.ref===reference && r.target===d.id &&
      (!batchTopic||batchTopic===categories[0]||r.category===batchTopic));
    const open=checks.filter(pending).sort((a,b)=>(b.override||b.score)-(a.override||a.score));
    return {d,top:open[0],count:open.length,fresh:!checks.length};
  }).filter(item=>item.fresh||item.count).sort((a,b)=>
    (b.top?.override||b.top?.score||0)-(a.top?.override||a.top?.score||0)||b.count-a.count);
  const chosen=batchIds.filter(id=>batchTargets.some(d=>d.id===id));
  const graph = page === 5;
  const graphTopic = category===categories[0] ? (s.topics?.[6]||category):category;
  const graphRows=all.filter(r=>r.category===graphTopic);
  const linked=docs.filter(d=>graphRows.some(r=>r.ref===d.id||r.target===d.id));
  const graphIndex=Math.min(graphPage,Math.max(0,Math.ceil(graphRows.length/6)-1));
  const graphSlice=graphRows.slice(graphIndex*6,graphIndex*6+6);
  const graphDocs=linked.filter(d=>graphSlice.some(r=>r.ref===d.id||r.target===d.id));
  const leftIds=new Set(graphSlice.map(r=>r.ref));
  const nodes = graph
    ? graphDocs.map(d=>{
        const left=leftIds.has(d.id);
        const group=graphDocs.filter(item=>leftIds.has(item.id)===left);
        return {id:d.id,data:{label:d.title},position:{x:left?0:575,y:group.indexOf(d)*85+(left?Math.max(0,graphDocs.length-group.length*2)*42:0)},
          style:{color:"#133e42",background:left?"#c1ede3":"#f0fafa",border:"1px solid #408987",borderRadius:10,width:215},
          sourcePosition:Position.Right,targetPosition:Position.Left}
      })
    : (history?.steps || []).map((label: string, i: number) => ({
        id: String(i),
        data: { label },
        position: { x: 180 * (i % 3), y: 130 * Math.floor(i / 3) },
      }));
  return (
    <div
      className={
        "canvas " +
        (dark ? "dark " : "") +
        (mini ? "mini " : "") +
        (mobile ? "mobile" : "")
      }
    >
      <header className="glass">
        <button
          className="hamb"
          aria-label="Navigation" aria-expanded={mobile}
          onClick={() => open(!mobile)}
        >
          <Menu />
        </button>
        {logo}
        <div className="crumb">
          Workspace <span>/</span> <b>{pages[page]}</b>
        </div>
        <button className="search" onClick={() => dialog("Search")}>
          <Search />
          <span>Search documents, citations, findings…</span>
          <kbd>Ctrl K</kbd>
        </button>
        <div className="tools">
          <button onClick={() => nav(1)}>
            <i />
            {model} · {s.runtime?.cloud ? "Cloud" : "Local"}
          </button>
          <button aria-pressed={dark} aria-label="Theme" onClick={() => theme(!dark)}>
            {dark ? <Sun /> : <Moon />}
          </button>
          <button aria-label="Notifications" onClick={() => nav(8)}>
            <Bell />
          </button>
          <button className="profile" onClick={() => nav(12)}>
            {user}
          </button>
        </div>
      </header>
      <div className="layout">
        <aside className="glass">
          <div className="switch">
            <Select
              label="Workspace"
              list={s.spaces}
              value={u.w}
              set={(id) => action("switch", { id })}
            />
            <button aria-label="Collapse menu" onClick={() => collapse(!mini)}>
              <PanelLeft />
            </button>
          </div>
          <nav>
            {pages.map((p, i) => {
              const Icon = icons[i];
              return (
                <button
                  className={i === page ? "active" : ""}
                  aria-current={i === page ? "page" : undefined}
                  title={p}
                  key={p}
                  onClick={() => nav(i)}
                >
                  <Icon />
                  <span>{p}</span>
                  {i === 8 && !!queue.length && (
                    <em className="pill gold">{queue.length}</em>
                  )}
                </button>
              );
            })}
          </nav>
          <button className="account" onClick={() => nav(12)}>
            {user}
            <ChevronsUpDown />
          </button>
        </aside>
        <main>
          <div className="heading">
            <div>
              <h1>{pages[page]}</h1>
              <p>
                {page === 0
                  ? "Compliance and risk intelligence across " +
                    docs.length +
                    " documents"
                  : u.space}
                {u.demo ? " · Synthetic demo" : ""}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              {write && [0, 2].includes(page) && btnUpload}
              {write && [0, 3].includes(page) && runButton}
              {page === 0 && (
                <button onClick={() => dialog("Filter")}>
                  <ListFilter />
                  {filter === severities[0] && category === categories[0]
                    ? "Filter"
                    : "Filtered"}
                </button>
              )}
            </div>
          </div>
          {jobs.length>0 && (activeJobs.length>0||[2,6].includes(page)) && (
            <section className="glass jobList" aria-label="Document processing">
              <div className="row"><h2>Document processing</h2><small>{activeJobs.length ? activeJobs.length+" active" : "Recent activity"}</small></div>
              {jobs.slice(0, Math.max(activeJobs.length,3)).map((job:Row)=>(
                <div className="jobItem" key={job.id}>
                  <div><b>{job.label}</b><small>{job.detail||job.state+" · "+job.done+" of "+job.total}</small></div>
                  <progress aria-label={job.label} value={job.done} max={job.total}/>
                  <span className={"pill "+(job.state==="Ready"?"green":job.state==="Failed"?"red":"gold")}>{job.state}</span>
                  {activeJobs.includes(job)&&<button onClick={()=>task("Stopping job",async()=>{await api("jobs/"+job.id+"/cancel",{}); await jobsQuery.refetch()})}>Cancel</button>}
                </div>
              ))}
            </section>
          )}
          {page === 0 && (
            <>
              <div className="stats">
                {stats.map(([name, n, badge, sub, i], j) => (
                  <button
                    className="glass"
                    key={name}
                    onClick={() => nav(Number(i))}
                  >
                    <div className="row">
                      <b>{name}</b>
                      <span className={"pill " + ["", "", "red", "gold"][j]}>
                        {badge}
                      </span>
                    </div>
                    <div className="metricValue">
                      <strong>{n.toLocaleString()}</strong>
                      <span aria-hidden="true">{[<FileText key="d"/>,<Share2 key="c"/>,<TriangleAlert key="f"/>,<CircleCheckBig key="r"/>][j]}</span>
                    </div>
                    <small>{sub}</small>
                  </button>
                ))}
              </div>
              <div className="pair">
                <section className="glass chart">
                  <h2>Risk Severity & Compliance Distribution</h2>
                  <p>Potential findings by severity and policy category</p>
                  <div className="tabs">
                    {["By Category", "By Severity", "Trend"].map((t, i) => (
                      <button
                        aria-pressed={i===tab} className={i === tab ? "chosen" : ""}
                        key={t}
                        onClick={() => choose(i)}
                      >
                        {t}
                      </button>
                    ))}
                  </div>
                  {tab === 2 ? (
                    <ResponsiveContainer width="100%" height={200}>
                      <LineChart
                        data={[...shown].reverse().map((r, i) => ({
                          check: i + 1,
                          score: r.override || r.score,
                        }))}
                      >
                        <XAxis dataKey="check" />
                        <YAxis width={30} />
                        <Tooltip />
                        <Line dataKey="score" stroke="#0f766e" dot={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  ) : (
                    <>
                      <div className="bars">
                        {groups.map((g: Row) => (
                          <button
                            key={g.name}
                            onClick={() => {
                              nav(4);
                              if (tab === 0) topic(g.name);
                              else filterBy(g.name);
                            }}
                          >
                            <span>{g.name}</span>
                            <div>
                              {g.parts.map((n: number, j: number) => (
                                <i
                                  key={j}
                                  title={levels[j] + " · " + n}
                                  style={{
                                    width: (n / max) * 100 + "%",
                                    background: colors[j],
                                  }}
                                />
                              ))}
                            </div>
                            <b>{g.count}</b>
                          </button>
                        ))}
                      </div>
                      <div className="legend">
                        {levels.map((l, i) => (
                          <span key={l}>
                            <i style={{ background: colors[i] }} />
                            {l}
                          </span>
                        ))}
                      </div>
                    </>
                  )}
                </section>
                <section className="glass recent">
                  <h2>Recent Compliance Assessments</h2>
                  {table(recent, true)}
                  <button className="more" onClick={() => nav(3)}>
                    View All {all.length} Checks <ArrowRight />
                  </button>
                </section>
              </div>
              <section className="glass pipeline">
                <div className="row">
                  <div>
                    <h2>Document Processing Pipeline</h2>
                    <p>
                      Ingestion and content processing · {total} indexed chunks
                    </p>
                  </div>
                  <small>Storage · {s.runtime?.cloud ? "Private Supabase" : "Private local"}</small>
                </div>
                <div className="stages">
                  {[
                    "Uploaded",
                    "Extracting",
                    "Chunking",
                    "Embedding",
                    "Indexing",
                    "Ready",
                  ].map((x, i) => (
                    <React.Fragment key={x}>
                      {i > 0 && <span />}
                      <button onClick={() => nav(2)}>
                        {x}
                        <small>
                          {
                            [
                              docs.length + " files",
                              "Text & tables",
                              "Clause lines",
                              s.encoder,
                              "Vector + BM25",
                              docs.length + " ready",
                            ][i]
                          }
                        </small>
                      </button>
                    </React.Fragment>
                  ))}
                </div>
              </section>
            </>
          )}
          {page === 1 && (
            <div className="research">
              <section className="glass">
                <h2>Research history</h2>
                {chats.map((h, i) => (
                  <button
                    key={h.id}
                    className={"source " + (chat === i ? "chosen" : "")}
                    onClick={() => {
                      reply(false);
                      focus(i);
                    }}
                  >
                    <span style={{display:"block"}}>{h.q}</span>
                    <small>
                      {Array.from(new Set(h.hits.map((hit: Row) => hit.title))).join(" · ") || "No matching passages"}
                    </small>
                  </button>
                ))}
                {chats.length > 0 && (
                  <button onClick={() => dialog("Clear history")}>
                    Clear history
                  </button>
                )}
                <h3>
                  Sources · {follow ? "Previous answer" : ids.length || "All"}
                </h3>
                <input
                  aria-label="Find a source"
                  placeholder="Filter sources…"
                  value={findSource}
                  onChange={(e) => sourceSearch(e.target.value)}
                />
                {!!ids.length && !follow && (
                  <button className="link" onClick={() => scope([])}>
                    Use all documents
                  </button>
                )}
                {docs
                  .filter((d) =>
                    d.title.toLowerCase().includes(findSource.toLowerCase()),
                  )
                  .map((d) => (
                    <label key={d.id}>
                      <input
                        type="checkbox"
                        disabled={follow}
                        checked={
                          follow
                            ? history?.hits.some((r: Row) => r.doc === d.id)
                            : ids.includes(d.id)
                        }
                        onChange={() =>
                          scope(
                            ids.includes(d.id)
                              ? ids.filter((x) => x !== d.id)
                              : [...ids, d.id],
                          )
                        }
                      />
                      {d.title}
                    </label>
                  ))}
              </section>
              <section className="glass">
                <div className="row">
                  <Select
                    label="Model"
                    list={s.models}
                    value={model}
                    set={setModel}
                  />
                  <Select
                    label="Retrieval"
                    list={s.modes}
                    value={mode}
                    set={setMode}
                  />
                  <label>
                    Top{" "}
                    <Select
                      label="Evidence count"
                      list={["1", "2", "3", "4"]}
                      value={limit}
                      set={topK}
                    />
                  </label>
                </div>
                <div className="engineInfo">
                  <Sparkles />
                  <div>
                    <b>
                      {model === "Cloudflare" ? s.runtime.cloudModel : model === "Ollama"
                        ? s.runtime?.ollama
                        : model === "Qwen Local"
                          ? "Qwen · GGUF"
                          : "Exact excerpts"}
                    </b>
                    <small>
                      {s.runtime?.cloud ? "Cloudflare processes passages and queries. Use fictional data." : model === "Extractive"
                        ? s.models.length > 1
                          ? "Choose a local model for AI drafts."
                          : "Run START-HP.bat and choose Qwen for local CPU drafts."
                        : (model==="Ollama" && s.runtime?.automatic ? "Auto device · " : "CPU · ") +
                          s.runtime.threads +
                          " threads · " +
                          s.runtime.context +
                          " context · one request at a time"}
                    </small>
                  </div>
                </div>
                {history ? (
                  <>
                    {history.previous && (
                      <small>Following up on “{history.previous}”</small>
                    )}
                    <h3>{history.q}</h3>
                    <p>
                      {history.mode} · {history.model} · {history.ms >= 1000 ? (history.ms/1000).toFixed(2)+" s" : history.ms+" ms"} · Cache{" "}
                      {history.cache}
                    </p>
                    {history.modelName&&<small>{history.modelName} · {history.cache!=="Miss"?"Cached answer":history.model==="Cloudflare"?"Workers AI":history.vramMiB==null?"VRAM reading unavailable":history.vramMiB>0?history.vramMiB+" MiB in GPU memory":"No GPU memory reported"}</small>}
                    {history.comparison && (
                      <div className="intervals" aria-label="Interval comparison">
                        <div className="row"><h2>{history.comparison.label}</h2>
                          <small>{history.comparison.items.length} sources</small>
                        </div>
                        {history.comparison.items.map((item: Row, i: number) => (
                          <button key={item.source} className={"interval " + (!i ? "baseline" : item.delta > 0 ? "longer" : "aligned")}
                            onClick={() => view(history.hits[item.source-1])}>
                            <span className="row"><strong>[{item.source}] {item.title}</strong><b>{item.duration}</b></span>
                            <span className="rail"><span style={{width: (100*item.hours/Math.max(...history.comparison.items.map((r: Row)=>r.hours)))+"%"}}/></span>
                            <span>{item.verdict}</span>
                          </button>
                        ))}
                        <small>Calculated from cited clauses. Select a row to check the original text.</small>
                      </div>
                    )}
                    {(history.warning ?? history.notice) && (
                      <article role="status" className="caution">{history.warning ?? history.notice}</article>
                    )}
                    {history.trace?.map((edge:Row)=><article key={edge.finding}>
                      <b>{edge.category} · {edge.classification}</b><p>{edge.ref} → {edge.target}</p>
                      {all.some(r=>r.id===edge.finding) && <button className="link" onClick={()=>dialog("Assessment details",all.find(r=>r.id===edge.finding)!)}>Review linked assessment</button>}
                    </article>)}
                    {history.timing && (
                      <details className="timing">
                        <summary>Response timing</summary>
                        <div className="row"><span>Retrieval</span><b>{history.timing.retrieval} ms</b></div>
                        {history.model!=="Extractive" && <div className="row"><span>Draft and checks</span><b>{history.timing.draft} ms</b></div>}
                        <div className="row"><span>Comparison</span><b>{history.timing.comparison} ms</b></div>
                      </details>
                    )}
                    {history.claims?.length > 0 ? (
                      <article className="answerDraft">
                        <b>AI draft · check against sources</b>
                        {history.claims.map((c: Row, i: number) => (
                          <p key={i}>
                            {c.text}{" "}
                            <button
                              className="link ref"
                              onClick={() => view(history.hits[c.source - 1])}
                            >
                              [{c.source}] {history.hits[c.source - 1].title}
                            </button>
                          </p>
                        ))}
                        <small>
                          {history.tokens} tokens used on this request
                        </small>
                      </article>
                    ) : (
                      history.hits.map((r: Row, i: number) => (
                        <article key={r.id}>
                          <button className="link" onClick={() => view(r)}>
                            [{i + 1}] {r.title}
                          </button>
                          <p>{r.text}</p>
                        </article>
                      ))
                    )}
                    {!history.hits.length && (
                      <article>{history.answer}</article>
                    )}
                    <div className="controls">
                      {!!history.hits.length && (
                        <button
                          onClick={() => {
                            reply(!follow);
                            document
                              .querySelector<HTMLTextAreaElement>("textarea")
                              ?.focus();
                          }}
                        >
                          {follow ? "New question" : "Follow up"}
                        </button>
                      )}
                      <button
                        onClick={() =>
                          navigator.clipboard
                            .writeText(history.answer)
                            .then(() => say("Copied"))
                            .catch(() => say("Clipboard unavailable"))
                        }
                      >
                        <Copy /> Copy answer
                      </button>
                    </div>
                  </>
                ) : (
                  <article>
                    <h2>Ask across your documents</h2>
                    {s.docs.some((d: Row)=>d.title==="Northstar Master Agreement") ? (
                      <button className="source quickcase" onClick={()=>{
                        setMode("Agentic"); topK("4");
                        ask("Compare backup requirements of Northstar and Meridian against the Internal Security Standard. Show the difference in hours and cite each source.");
                        document.querySelector<HTMLTextAreaElement>("textarea")?.focus();
                      }}>
                        <b>Compare backup intervals →</b>
                        Northstar and Meridian against the internal standard
                      </button>
                    ) : null}
                    <p>Find exact clauses with verified source links.</p>
                    <button
                      className="source"
                      onClick={() =>
                        ask(
                          "How long can Meridian retain customer records after termination?",
                        )
                      }
                    >
                      How long can Meridian retain customer records after
                      termination?
                    </button>
                  </article>
                )}
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (z.string().trim().min(2).safeParse(question).success)
                      task(
                        model === "Extractive"
                          ? "Retrieving and checking evidence"
                          : "Drafting and checking citations…",
                        async () => {
                          await api("ask", {
                            q: question,
                            ids: follow ? [] : ids,
                            mode,
                            model,
                            k: Number(limit),
                            parent: follow ? history.id : "",
                          });
                          reply(false);
                          ask("");
                          focus(0);
                        },
                      );
                  }}
                >
                  {follow && (
                    <small>
                      Follow-up uses only the previous answer’s cited documents.
                    </small>
                  )}
                  <textarea
                    aria-label="Question"
                    onKeyDown={(e)=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter"&&!e.nativeEvent.isComposing){
                      e.preventDefault();e.currentTarget.form?.requestSubmit();
                    }}}
                    value={question}
                    onChange={(e) => ask(e.target.value)}
                    required
                    maxLength={450}
                    placeholder={
                      follow
                        ? "Ask about the previous answer’s documents…"
                        : "Ask about a policy or contract…"
                    }
                  />
                  <button className="primary">
                    <Send />
                    Ask AegisAI
                  </button>
                </form>
                <small>
                  Ctrl + Enter to ask. Drafts use up to four passages. Verify applicability
                  before making decisions.
                </small>
              </section>
              <section className="glass">
                <h2>Supporting evidence</h2>
                {!history?.hits.length && (
                  <p className="empty">
                    {history
                      ? "No matching passages for this question."
                      : "Ask a question to see the original passages here."}
                  </p>
                )}
                {history?.hits.map((r: Row, i: number) => (
                  <article key={r.id}>
                    <small>
                      [{i + 1}] {r.rankScore==null?"Linked assessment clause":"Exact match · rank score "+r.rankScore}
                    </small>
                    {citation(r)}
                  </article>
                ))}
              </section>
            </div>
          )}
          {page === 2 && (
            <section className="glass">
              <div className="controls">
                <input
                  placeholder="Search documents"
                  value={query}
                  onChange={(e) => {
                    move(0);
                    search(e.target.value);
                  }}
                />
                <Select
                  label="Document type"
                  list={["All types", ...new Set(docs.map((d) => d.kind))]}
                  set={(v) => {
                    setType(v);
                    move(0);
                  }}
                  value={docType}
                />
                <Select
                  label="Sort"
                  list={["Latest", "Name"]}
                  set={order}
                  value={sort}
                />
              </div>
              {filtered.slice(offset, offset + 10).map((d) => (
                <button className="doc" key={d.id} onClick={() => view(d)}>
                  <FileText />
                  <div>
                    <b>{d.title}</b>
                    <small>
                      {d.restricted?"Admins only · ":""}{d.kind} · v{d.version} · {d.rows.length} chunks ·{" "}
                      {stamp(d.created)}
                    </small>
                  </div>
                  <span className="pill green">{d.rows.some((r:Row)=>r.ocr)?"OCR · Ready":"Ready"}</span>
                  <ChevronRight />
                </button>
              ))}
              <div className="row">
                <button disabled={!offset} onClick={() => move(offset - 10)}>
                  Previous
                </button>
                {filtered.length} documents
                <button
                  disabled={offset + 10 >= filtered.length}
                  onClick={() => move(offset + 10)}
                >
                  Next
                </button>
              </div>
            </section>
          )}
          {[3, 4, 8].includes(page) && (
            <section className="glass">
              {page === 3 && write && (
                <>
                  <h2>Compare documents</h2>
                  <p>
                    Choose two files, then select Run Analysis above. Open a
                    result row to inspect both clauses and review the finding.
                  </p>
                  <div className="controls">
                    <label>
                      Reference
                      <Select
                        label="Reference"
                        list={docs}
                        value={refDoc || docs.at(-1)?.id || ""}
                        set={policy}
                      />
                    </label>
                    <label>
                      Target
                      <Select
                        label="Target"
                        list={docs}
                        value={target || docs[0]?.id || ""}
                        set={contract}
                      />
                    </label>
                  </div>
                </>
              )}
              <div className="controls">
                {filters}
                <Select
                  list={["Latest", "Highest score", "Name"]}
                  label="Sort"
                  value={sort}
                  set={order}
                />
              </div>
              <p>
                Preliminary checks · Open a row to verify the evidence and
                record a decision.
              </p>
              {table(
                (page === 3
                  ? all.filter(
                      (r) =>
                        (!refDoc || refDoc === r.ref) &&
                        (!target || target === r.target),
                    )
                  : page === 8
                    ? queue
                    : risks
                )
                  .filter(visible)
                  .sort((a, b) =>
                    sort === "Highest score"
                      ? (b.override || b.score) - (a.override || a.score)
                      : sort === "Name"
                        ? title(a.target).localeCompare(title(b.target))
                        : 0,
                  ),
              )}
            </section>
          )}
          {page===6&&write&&<section className="glass batch">
            <h2>Batch policy review</h2><small>{s.runtime.database} · {s.runtime.worker}</small>
            <p>Compare a reference with up to 100 documents. Existing decisions stay in place. New conflicts go to the Review Queue.</p>
            <div className="controls">
              <label>Reference<Select list={docs} label="Batch reference" value={reference} set={(id)=>{selectRef(id);selectBatch([])}}/></label>
              <label>Requirement<Select label="Batch category" list={categories} value={batchTopic||categories[0]} set={selectTopic}/></label>
            </div>
            <div className="row">
              <button className="link" onClick={()=>selectBatch(chosen.length?[]:batchTargets.slice(0,100).map(d=>d.id))}>{chosen.length?"Clear targets":"Select up to 100 targets"}</button>
              <small>{chosen.length} selected</small>
            </div>
            <details className="reviewPlan">
              <summary>Review plan · {reviewPlan.length} targets</summary>
              <p>Open findings come first by highest score, then documents with no checks for this selection. Completed targets are excluded. Click a score to inspect the source clauses.</p>
              {reviewPlan.slice(0,5).map(({d,top,count})=><div className="row" key={d.id}>
                <span>{d.title} · v{d.version}</span>
                {top?<button className="link" onClick={()=>dialog("Assessment details",top)}>{count} open · {top.override||top.score}/25</button>:<small>Unchecked</small>}
              </div>)}
              <button disabled={!reviewPlan.length} onClick={()=>selectBatch(reviewPlan.slice(0,100).map(i=>i.d.id))}>Use review plan</button>
            </details>
            <div className="batchGrid">{batchTargets.map(d=><label key={d.id}>
              <input type="checkbox" checked={chosen.includes(d.id)} disabled={!chosen.includes(d.id)&&chosen.length>=100}
                onChange={()=>selectBatch(chosen.includes(d.id)?chosen.filter(id=>id!==d.id):[...chosen,d.id])}/>{d.title} · v{d.version}
            </label>)}</div>
            <button className="primary" disabled={!chosen.length||!!busy} onClick={()=>task("Scheduling policy checks",async()=>{
              await api("jobs/batch",{reference,targets:chosen,category:batchTopic===categories[0]?"":batchTopic});
              selectBatch([]);await jobsQuery.refetch();return {message:"Review queued"}
            })}><Workflow/>Run batch review</button>
          </section>}
          {[5, 6].includes(page) && (
            <section className="glass">
              {graph ? (
                <div className="controls">
                  <Select
                    list={s.topics}
                    value={graphTopic}
                    set={v=>{topic(v);setGraphPage(0)}}
                    label="Relationship"
                  />
                  <p>{graphRows.length} checks · {linked.length} documents · Select a connection to inspect its evidence.</p>

                  {graphRows.length>0&&<button onClick={()=>{
                    const r=graphRows[0];scope([r.ref,r.target]);setMode("Graph");topK("4");nav(1);
                    ask("Compare "+graphTopic+" in "+title(r.target)+" and "+title(r.ref)+". Cite the original clauses.")
                  }}>Ask about latest link</button>}
                </div>
              ) : (
                <>
                  <h2>
                    {history?.q ||
                      "Run a research query to inspect its workflow"}
                  </h2>
                  <p>{history?.attempts?.join(" → ")}</p>
                </>
              )}
              {graph&&graphRows.length>0&&<div className="graphLegend">
                <small>Checks {graphIndex*6+1}–{graphIndex*6+graphSlice.length} of {graphRows.length}</small>
                <button disabled={!graphIndex} onClick={()=>setGraphPage(graphIndex-1)}>Previous links</button>
                <button disabled={(graphIndex+1)*6>=graphRows.length} onClick={()=>setGraphPage(graphIndex+1)}>Next links</button>
              </div>}
              <div className="graphFrame">
                <ReactFlow
                  key={category+graphIndex+page+nodes.length}
                  nodesConnectable={false}
                  minZoom={0.2}
                  maxZoom={2}
                  fitViewOptions={{padding:0.12,maxZoom:1.15}}
                  nodes={nodes}
                  onEdgeClick={(_,edge)=>{const item=graphRows.find(r=>r.id===edge.id);if(graph&&item)dialog("Assessment details",item)}}
                  edges={graph?graphSlice.filter(r=>nodes.some(n=>n.id===r.ref)&&nodes.some(n=>n.id===r.target)).map(r=>({
                    id:r.id,source:r.ref,target:r.target,label:r.classification,style:{stroke:r.classification==="Consistent"?"#167769":"#a82c38",strokeWidth:2}
                  })):nodes.slice(1).map((n: Row, i: number) => ({
                    id: "e" + i,
                    source: graph ? "root" : String(i),
                    target: n.id,
                  }))}
                  onNodeClick={(_, n) => {
                    if (graph && doc(n.id)) view(doc(n.id)!);
                  }}
                  fitView
                >
                  <Background />
                  <Controls />
                </ReactFlow>
              </div>
              {graph&&<div className="graphLegend">{graphSlice.map(r=>
                <button key={r.id} onClick={()=>dialog("Assessment details",r)}>{title(r.target)} · {r.classification}</button>)}</div>}
            </section>
          )}
          {page === 7 && (
            <section className="glass">
              <h2>Retrieval comparison</h2>
              <p>
                Compare the top result and elapsed time on one question across
                all modes. Full labeled benchmarks are in the project reports.
              </p>
              <form
                onSubmit={form((d) =>
                  task("Comparing retrieval modes", async () => {
                    let list = [];
                    for (let mode of s.modes)
                      list.push(await api("ask", { q: d.q, mode, k: 3 }));
                    setResults(list);
                  }),
                )}
              >
                <input
                  name="q"
                  required
                  minLength={2}
                  placeholder="Enter a benchmark question"
                />
                <button className="primary">Compare modes</button>
              </form>
              {results.map((r) => (
                <article key={r.mode}>
                  <b>
                    {r.mode} · {r.ms} ms
                  </b>
                  {r.hits[0] ? citation(r.hits[0]) : r.answer}
                </article>
              ))}
            </section>
          )}
          {page === 9 && (
            <section className="glass">
              <div className="row">
                <h2>Assessment report</h2>
                <div className="controls">
                  <button
                    onClick={() =>
                      download(all.filter(visible), "AegisAI-draft")
                    }
                  >
                    <Download /> JSON
                  </button>
                  <button onClick={() => window.print()}>Print / PDF</button>
                </div>
              </div>
              <div className="controls">{filters}</div>
              <p>
                Filtered exports are working copies. This report does
                not provide legal advice.
              </p>
              {s.report&&<article className="reportGate">
                <div className="row"><b>{s.report.restricted?"Accessible assessments":"Full assessment report"} · {s.report.count} checks</b>
                  <span className={"pill "+(s.report.approval?"green":"gold")}>{s.report.approval?"Approved":"Draft"}</span>
                </div>
                {s.report.approval ? <>
                  <p>Approved by {s.report.approval.actor} · {stamp(s.report.approval.created)}</p>
                  <button onClick={()=>download({report:s.report,assessments:all.map(({assignee,...item})=>item),documents:docs.map(d=>({id:d.id,title:d.title,version:d.version,digest:d.digest}))},"AegisAI-approved")}><Download/>Approved JSON</button>
                </> : <>
                  <p>{s.report.outstanding} checks awaiting a decision. {s.report.restricted?"Full approval requires access to all documents.":"Approval covers all current assessments, regardless of filters."}</p>
                  {review&&!s.report.restricted&&<button disabled={!!s.report.outstanding||!s.report.count} onClick={()=>dialog("Approve report",s.report)}>Approve full report</button>}
                </>}
              </article>}
              {table(all.filter(visible))}
            </section>
          )}
          {[10, 11].includes(page) && (
            <section className="glass">
              {page === 10 && (
                <article>
                  <h2>Research usage</h2>
                  <p>
                    {chats.length} saved queries ·{" "}
                    {chats.reduce((n, h) => n + h.tokens, 0)} LLM tokens ·{" "}
                    {chats.length
                      ? Math.round(
                          chats.reduce((n, h) => n + h.ms, 0) / chats.length,
                        ) + " ms average"
                      : "No latency samples"}{" "}
                    · {s.runtime?.cloud ? "Check usage in Cloudflare" : "Local compute cost unmeasured"}
                  </p>
                </article>
              )}
              <div className="scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Time</th>
                      <th>Actor</th>
                      <th>Activity</th>
                      <th>Duration</th>
                    </tr>
                  </thead>
                  <tbody>
                    {events.map((e, i) => (
                      <tr key={i}>
                        <td>{stamp(e.created)}</td>
                        <td>{e.actor}</td>
                        <td>{e.action}</td>
                        <td>{e.ms != null ? e.ms + " ms" : "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}
          {page === 12 && (
            <div className="pair settings">
              <section className="glass">
                <h2>
                  {u.name} · {u.role}
                </h2>
                <p>
                  {u.demo
                    ? "Temporary demo session. Sign out to register a persistent account."
                    : u.email}
                </p>
                <button
                  onClick={() =>
                    task("Signing out", async () => {
                      await api("auth/logout", {});
                      location.reload();
                    })
                  }
                >
                  <LogOut />
                  Sign out
                </button>
                {!u.demo&&<details onToggle={e=>{if(!e.currentTarget.open)setRecoveryCode("")}}>
                  <summary>Account recovery</summary>
                  <p>Keep the code offline. Valid once for 30 days. A new code replaces the previous one. Resetting your password signs out other sessions.</p>
                  <form onSubmit={e=>{e.preventDefault();const f=e.currentTarget;const password=new FormData(f).get("password");f.reset();setRecoveryCode("");task("Creating code",async()=>{const r=await api("account/recovery-code",{password});setRecoveryCode(r.code)})}}>
                    <input name="password" type="password" autoComplete="current-password" placeholder="Current password" required/>
                    <button disabled={!!busy}>Create recovery code</button>
                  </form>
                  {recoveryCode&&<p role="status" style={{overflowWrap:"anywhere"}}>Save this code now · <code>{recoveryCode}</code></p>}
                </details>}
                <h3>New workspace</h3>
                <form onSubmit={form((d) => action("new", { value: d.name }))}>
                  <input name="name" placeholder="Workspace name" required />
                  <button>Create workspace</button>
                </form>
              </section>
              <section className="glass">
                <h2>Workspace access</h2>
                {admin ? (
                  <>
                    {s.members.map((m: Row, i: number) => (
                      <p key={i}>
                        {m.name} · {m.role}
                      </p>
                    ))}
                    <form onSubmit={form((d) => action("invite", d))}>
                      <input
                        name="value"
                        type="email"
                        placeholder="Registered user's email"
                        required
                      />
                      <select name="extra">
                        <option>Analyst</option>
                        <option>Reviewer</option>
                        <option>Remove</option>
                      </select>
                      <button>Update membership</button>
                    </form>
                    <h3>Impact for new assessments</h3>
                    <Select
                      label="Impact"
                      list={[
                        { id: 0, title: "Category default" },
                        1,
                        2,
                        3,
                        4,
                        5,
                      ]}
                      value={u.impact}
                      set={(v) => action("impact", { number: +v })}
                    />
                  </>
                ) : (
                  <p>Managed by your administrator</p>
                )}
              </section>
            </div>
          )}
        </main>
      </div>
      {modal && (
        <div
          className="veil"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) show("");
          }}
        >
          <section aria-modal="true" tabIndex={-1} role="dialog" aria-label={modal} className="dialog glass">
            <div className="row">
              <h2>{modal}</h2>
              <button aria-label="Close" onClick={() => show("")}>
                <X />
              </button>
            </div>
            {modal==="Approve report"&&<>
              <p>Approve all {selected.count} assessments? New decisions and changes to the document set require a fresh approval.</p>
              <button className="primary" onClick={()=>action("approve-report",{id:selected.digest})}>Confirm approval</button>
            </>}
            {modal === "Filter" && (
              <div className="controls">
                {filters}
                <button className="primary" onClick={() => show("")}>
                  Apply
                </button>
                <button onClick={() => nav(0)}>Reset</button>
              </div>
            )}
            {modal === "Search" && (
              <>
                <input
                  autoFocus
                  placeholder="Find a document, passage or risk"
                  value={query}
                  onChange={(e) => search(e.target.value)}
                />
                {pages.map(
                  (p, i) =>
                    p.toLowerCase().includes(query.toLowerCase()) && (
                      <button className="doc" key={p} onClick={() => nav(i)}>
                        {p}
                      </button>
                    ),
                )}
                {query &&
                  docs
                    .flatMap((d) => d.rows)
                    .filter((r) =>
                      (r.title + " " + r.text)
                        .toLowerCase()
                        .includes(query.toLowerCase()),
                    )
                    .slice(0, 10)
                    .map(citation)}
                {query &&
                  risks
                    .filter((r) =>
                      r.category.toLowerCase().includes(query.toLowerCase()),
                    )
                    .slice(0, 5)
                    .map((r) => (
                      <button
                        key={r.id}
                        className="source"
                        onClick={() => dialog("Assessment details", r)}
                      >
                        {r.category} · {title(r.target)}
                      </button>
                    ))}
              </>
            )}
            {modal === "Upload Document" && (
              <>
                <Select
                  label="Category"
                  value={kind}
                  list={[
                    "Contract",
                    "Policy",
                    "DPA",
                    "SLA",
                    "Agreement",
                    "Regulation",
                  ]}
                  set={type}
                />
                {admin&&<label><input type="checkbox" checked={privateUpload} onChange={e=>setPrivateUpload(e.target.checked)}/> Admins only · index privately</label>}
                <input
                  hidden
                  ref={file}
                  type="file"
                  multiple
                  accept=".txt,.md,.docx,.pdf"
                  onChange={(e) => upload(e.target.files)}
                />
                <button
                  className="drop"
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={(e) => {
                    e.preventDefault();
                    upload(e.dataTransfer.files);
                  }}
                  onClick={() => file.current?.click()}
                >
                  <UploadCloud />
                  Drop files here or choose documents
                  <small>PDF, DOCX, TXT, Markdown · {s.runtime?.cloud ? "4 MB per file, 25 PDF pages, 160 passages" : "8 MB per file"}</small>
                  {s.runtime?.cloud && <small>Fictional files only. Supabase stores uploads and Cloudflare embeds their text.</small>}
                  <small>{s.runtime?.ocr?"English OCR enabled for scanned PDF pages":"Text PDFs only · OCR unavailable"}</small>
                </button>
              </>
            )}
            {modal === "Document viewer" && current && (
              <>
                <h3>
                  {current.title} · v{current.version}
                </h3>
                <div className="controls">
                  {admin&&<button onClick={()=>{
                    if(window.confirm(current.restricted?"Share this document and its assessments with all workspace members?":"Restrict this document and its assessments to admins? Related reviewer assignments will be cleared. Previously downloaded copies cannot be recalled."))action("access",{id:current.id,value:current.restricted?"workspace":"admin"})
                  }}>{current.restricted?"Share with workspace":"Restrict to admins"}</button>}
                  <a href={"/api/file/" + current.id} target="_blank">
                    Open original ↗
                  </a>
                  {write && (
                    <button
                      onClick={() => action("reindex", { id: current.id })}
                    >
                      Reindex
                    </button>
                  )}
                  {admin && (
                    <button onClick={() => dialog("Delete document", current)}>
                      Delete
                    </button>
                  )}
                </div>
                <input
                  placeholder="Search passages"
                  value={query}
                  onChange={(e) => search(e.target.value)}
                />
                {current.filename.toLowerCase().endsWith(".pdf") && (
                  <iframe
                    title="PDF"
                    src={
                      "/api/file/" +
                      current.id +
                      "#page=" +
                      (selected.page || 1)
                    }
                    width="100%"
                    height="300"
                  />
                )}
                {current.rows
                  .filter((r: Row) =>
                    r.text.toLowerCase().includes(query.toLowerCase()),
                  )
                  .map((r: Row) => (
                    <article
                      key={r.id}
                      className={r.id === selected.id ? "highlight" : ""}
                      ref={(el) => {
                        if (el && r.id === selected.id)
                          el.scrollIntoView({ block: "center" });
                      }}
                    >
                      <small>
                        {r.page ? "Page " + r.page + " · " : ""}Section{" "}
                        {r.section}
                      </small>
                      {r.text}
                    </article>
                  ))}
              </>
            )}
            {modal === "Delete document" && (
              <>
                <p>
                  Remove this file, its findings and all workspace research
                  history?
                </p>
                <button
                  onClick={async () => {
                    await action("delete", { id: selected.id });
                    scope([]);
                    reply(false);
                    focus(0);
                    setResults([]);
                    contract("");
                    policy("");
                  }}
                >
                  Confirm deletion
                </button>
              </>
            )}
            {modal === "Clear history" && (
              <button
                onClick={() => {
                  reply(false);
                  focus(0);
                  action("clear");
                }}
              >
                Confirm clear
              </button>
            )}
            {modal === "Assessment details" && (
              <>
                <h3>
                  {selected.category} · {selected.classification}
                </h3>
                <p>{selected.reason}</p>
                <article>
                  Initial risk {selected.score} ·{" "}
                  {selected.classification === "Consistent"
                    ? "Matched baseline"
                    : selected.likelihood +
                      " likelihood × " +
                      selected.impact +
                      " impact"}
                  <p>{selected.remediation}</p>
                </article>
                {citation(selected.requirement)}
                {selected.clause && citation(selected.clause)}
                <p>
                  {selected.status} · {selected.reviewer} {selected.note}
                </p>
                {admin&&<form className="controls" onSubmit={form(d=>action("assign",{id:selected.id,value:d.value}))}>
                  <select name="value" aria-label="Assign reviewer" defaultValue={selected.assignee?.u||""}>
                    <option value="">Shared review queue</option>
                    {s.members.filter((m:Row)=>m.role!=="Analyst").map((m:Row)=>
                      <option key={m.u} value={m.u}>{m.name} · {m.role}</option>)}
                  </select>
                  <button>Save assignment</button>
                </form>}
                {!!s.decisions?.some((r: Row) => r.finding === selected.id) && (
                  <details>
                    <summary>Review history</summary>
                    {s.decisions
                      .filter((r: Row) => r.finding === selected.id)
                      .map((r: Row, i: number) => (
                        <article key={i}>
                          <b>
                            {r.previous ? r.previous+" → " : ""}{r.status} · {r.score}/25
                          </b>
                          <small>
                            {r.actor} ·{" "}
                            {r.created ? stamp(r.created) : "Imported from V1"}
                          </small>
                          {r.note}
                        </article>
                      ))}
                  </details>
                )}
                {selected.assignee&&<small>Assigned to {selected.assignee.name}</small>}
                {review && (admin||!selected.assignee||selected.assignee.u===u.u) && (
                  <form
                    onSubmit={form((d) =>
                      action("review", {
                        ...d,
                        id: selected.id,
                        number: +d.number,
                      }),
                    )}
                  >
                    <select
                      aria-label="Decision"
                      name="value"
                      defaultValue={
                        selected.status === "Matched"
                          ? "Pending review"
                          : selected.status
                      }
                    >
                      {[
                        "Approved",
                        "Rejected",
                        "Needs clarification",
                        "Pending review",
                        "Archived",
                      ].map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                    <input
                      type="number"
                      min={1}
                      max={25}
                      name="number"
                      placeholder="Optional score override (1–25)"
                      defaultValue={selected.override || ""}
                    />
                    <input
                      required
                      maxLength={500}
                      name="extra"
                      placeholder="Review note or reason for override"
                    />
                    <button className="primary">Save decision</button>
                  </form>
                )}
              </>
            )}
          </section>
        </div>
      )}
      {toast}
    </div>
  );
}
