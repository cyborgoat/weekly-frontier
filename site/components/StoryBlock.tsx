import { Link2 } from "lucide-react";
import { StorySource } from "@/components/StorySource";
import type { Story } from "@/lib/content";

export function StoryBlock({ story, number }: { story: Story; number: number }) {
  return (
    <article id={story.id} tabIndex={-1} className="border-b py-8 last:border-0 md:py-10">
      <div className="mb-3 flex items-center justify-between">
        <span className="font-mono text-sm text-brand">{String(number).padStart(2, "0")}</span>
        <a href={`#${story.id}`} aria-label={`Permalink to ${story.title}`} title="Story permalink"
          className="-my-2 inline-flex size-10 items-center justify-center text-muted-foreground hover:text-brand">
          <Link2 className="size-4" aria-hidden="true" />
        </a>
      </div>
      <h3 className="story-headline mb-3">
        {story.sourceUrl ? (
          <a href={story.sourceUrl} className="headline-link" target="_blank" rel="noopener noreferrer">
            {story.title}
          </a>
        ) : story.title}
      </h3>
      <StorySource story={story} />
      {story.summary && <p className="reading-copy mt-5">{story.summary}</p>}
      {story.whyItMatters && (
        <div className="mt-5">
          <h4 className="mb-1 font-serif text-xl font-semibold tracking-tight">Why it matters</h4>
          <p className="reading-copy text-foreground/80">{story.whyItMatters}</p>
        </div>
      )}
      {story.tags.length > 0 && (
        <p className="mt-5 text-sm leading-relaxed text-muted-foreground">
          <span className="sr-only">Tags: </span>{story.tags.join(", ")}
        </p>
      )}
    </article>
  );
}
