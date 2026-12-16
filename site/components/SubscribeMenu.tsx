"use client";

import { Rss } from "lucide-react";
import { Popover } from "radix-ui";
import { Button } from "@/components/ui/button";
import { feedUrl, TOPIC_LABELS, TOPICS } from "@/lib/site";

const feeds = [
  { label: "All topics", stem: "feed" },
  ...TOPICS.map((topic) => ({ label: TOPIC_LABELS[topic], stem: `feeds/${topic}` })),
];

export function SubscribeMenu({ side = "bottom" }: { side?: "top" | "bottom" }) {
  return (
    <Popover.Root>
      <Popover.Trigger asChild>
        <Button className="h-10 rounded-sm px-2.5 text-[13px] shadow-none hover:bg-brand hover:text-brand-foreground sm:px-4 sm:text-sm">
          <Rss aria-hidden="true" className="hidden sm:block" />
          Subscribe
        </Button>
      </Popover.Trigger>
      <Popover.Portal>
        <Popover.Content align="end" side={side} sideOffset={10} collisionPadding={12}
          aria-label="Subscription feeds"
          className="z-50 max-h-[var(--radix-popover-content-available-height)] w-72 overflow-auto rounded-sm border bg-popover px-5 py-4 text-popover-foreground shadow-lg">
          <p className="mb-2 font-serif text-2xl">Follow in your reader</p>
          {feeds.map(({ label, stem }) => (
            <div key={stem} className="flex items-center gap-4 border-t text-sm">
              <span className="mr-auto">{label}</span>
              <a href={feedUrl(stem + ".rss")} className="text-link py-3" aria-label={`${label} RSS feed`}>RSS</a>
              <a href={feedUrl(stem)} className="text-link py-3" aria-label={`${label} Atom feed`}>Atom</a>
            </div>
          ))}
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  );
}
