"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { ArrowUp } from "lucide-react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { StoryBlock } from "@/components/StoryBlock";
import type { Story } from "@/lib/content";

const sortOptions = [
  { value: "editorial", label: "Editorial order" },
  { value: "newest", label: "Newest first" },
  { value: "oldest", label: "Oldest first" },
];

function readingOrder(stories: Story[], sort: string) {
  const ordered = [...stories];
  if (sort !== "editorial") {
    ordered.sort((a, b) => {
      const first = Date.parse(a.published ?? "");
      const second = Date.parse(b.published ?? "");
      if (Number.isNaN(first)) return Number.isNaN(second) ? 0 : 1;
      if (Number.isNaN(second)) return -1;
      return sort === "newest" ? second - first : first - second;
    });
  }
  const grouped = sort === "editorial" && stories.some((story) => story.section);
  const sections = new Map<string, Story[]>();
  for (const story of ordered) {
    const label = grouped ? story.section || "Other stories" : "Stories";
    if (!sections.has(label)) sections.set(label, []);
    sections.get(label)!.push(story);
  }
  let offset = 0;
  const groups = Array.from(sections, ([label, items]) => {
    const id = "section-" + label.toLowerCase().replace(/[^a-z0-9]+/g, "-");
    const group = { id, label, items, offset };
    offset += items.length;
    return group;
  });
  const links = groups.length > 1
    ? groups.map(({ id, label, items }) => ({ id, label, count: items.length }))
    : ordered.map(({ id, title }) => ({ id, label: title, count: 0 }));
  return { groups, links };
}

export function BriefingStories({ stories }: { stories: Story[] }) {
  const [sort, setSort] = useState("editorial");
  const { groups, links } = useMemo(() => readingOrder(stories, sort), [stories, sort]);
  const [active, setActive] = useState(links[0]?.id);
  const progress = useRef<HTMLDivElement>(null);
  const content = useRef<HTMLDivElement>(null);
  const index = useRef<HTMLOListElement>(null);

  useEffect(() => {
    const list = content.current;
    if (!list || !links.length) return;
    const targets = links.map(({ id }) => document.getElementById(id));
    let frame = 0;
    const update = () => {
      const { top, height } = list.getBoundingClientRect();
      const distance = Math.max(1, height - window.innerHeight);
      const fraction = Math.max(0, Math.min(1, -top / distance));
      if (progress.current) progress.current.style.transform = `scaleX(${fraction})`;
      let current = links[0].id;
      for (const target of targets) {
        if (!target) continue;
        if (fraction < 1 && target.getBoundingClientRect().top > window.innerHeight * 0.25) break;
        current = target.id;
      }
      setActive(current);
    };
    const schedule = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(update);
    };
    schedule();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
    };
  }, [links]);

  useEffect(() => {
    const list = index.current;
    const item = list?.querySelector<HTMLElement>('[aria-current="location"]');
    if (!list || !item) return;
    if (item.offsetTop < list.scrollTop) list.scrollTop = item.offsetTop;
    else if (item.offsetTop + item.offsetHeight > list.scrollTop + list.clientHeight) {
      list.scrollTop = item.offsetTop + item.offsetHeight - list.clientHeight;
    }
  }, [active]);

  if (!stories.length) return <p className="mt-8 text-muted-foreground">No stories in this briefing yet.</p>;

  return (
    <div className="mt-7 grid items-start border-t-2 border-foreground lg:grid-cols-[15rem_minmax(0,1fr)] lg:gap-16">
      {stories.length > 1 && (
        <div ref={progress} aria-hidden="true" className="fixed inset-x-0 top-0 z-40 h-0.5 origin-left scale-x-0 bg-brand" />
      )}
      <aside className="flex flex-wrap items-center justify-between gap-3 border-b py-4 lg:sticky lg:top-6 lg:block lg:border-0 lg:py-8">
        {links.length > 1 && (
          <nav aria-label="In this issue" className="hidden lg:block">
            <h2 className="section-kicker mb-3 text-foreground">In this issue</h2>
            <ol ref={index} className="relative max-h-[55vh] divide-y overflow-y-auto overscroll-contain">
              {links.map(({ id, label, count }) => (
                <li key={id}>
                  <a href={`#${id}`} aria-current={active === id ? "location" : undefined}
                    className="flex items-baseline justify-between gap-3 py-3 pr-1 text-sm text-muted-foreground hover:text-foreground focus-visible:outline-offset-[-2px] aria-[current]:font-medium aria-[current]:text-brand">
                    <span className="line-clamp-2">{label}</span>
                    {count > 0 && <span className="font-mono text-xs">{count}</span>}
                  </a>
                </li>
              ))}
            </ol>
          </nav>
        )}
        {links.length > 1 && (
          <div className="lg:hidden">
            <Select value="" onValueChange={(id) => { window.location.hash = id; }}>
              <SelectTrigger aria-label="Jump to section or story" className="border-0 bg-transparent px-0 shadow-none">
                <SelectValue placeholder="In this issue" />
              </SelectTrigger>
              <SelectContent>
                {links.map(({ id, label }) => (
                  <SelectItem key={id} value={id}>{label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        )}
        {stories.length > 1 && (
          <div className="lg:mt-5 lg:border-t lg:pt-5">
            <Select value={sort} onValueChange={setSort}>
              <SelectTrigger aria-label="Sort stories" className="min-w-36 border-0 bg-transparent px-0 shadow-none">
                <SelectValue>{sortOptions.find(({ value }) => value === sort)?.label}</SelectValue>
              </SelectTrigger>
              <SelectContent>
                {sortOptions.map(({ value, label }) => (
                  <SelectItem key={value} value={value}>{label}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        )}
      </aside>
      <div ref={content} className="min-w-0">
        {groups.map(({ id, label, items, offset }) => (
          <section key={id} id={id} tabIndex={-1} aria-labelledby={`${id}-heading`}>
            <h2 id={`${id}-heading`} className={label === "Stories" ? "sr-only" : "section-kicker border-b py-5 text-brand lg:pt-8"}>
              {label}
            </h2>
            {items.map((story, i) => (
              <StoryBlock key={story.id} story={story} number={offset + i + 1} />
            ))}
          </section>
        ))}
        <a className="text-link inline-flex items-center gap-2" href="#briefing">
          <ArrowUp className="size-4" aria-hidden="true" /> Back to top
        </a>
      </div>
    </div>
  );
}
