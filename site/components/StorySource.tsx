import { ArrowUpRight } from "lucide-react";
import type { Story } from "@/lib/content";

export function StorySource({ story }: { story: Story }) {
  const { sourceUrl, sourceLabel, published, sourceType } = story;
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm text-muted-foreground">
      {sourceUrl && sourceLabel && (
        <a href={sourceUrl} target="_blank" rel="noopener noreferrer"
          className="headline-link inline-flex items-center gap-0.5 font-medium text-foreground">
          {sourceLabel}<ArrowUpRight aria-hidden="true" className="size-3.5 text-brand" />
        </a>
      )}
      {[published, sourceType].map((value) => value && (
        <span key={value} className="not-first:before:mr-2 not-first:before:content-['·']">{value}</span>
      ))}
    </div>
  );
}
