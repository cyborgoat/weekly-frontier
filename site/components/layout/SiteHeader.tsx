"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu } from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { SubscribeMenu } from "@/components/SubscribeMenu";
import { ThemeToggleButton } from "@/components/theme-toggle-button";
import { Button } from "@/components/ui/button";
import {
  Sheet, SheetClose, SheetContent, SheetHeader, SheetTitle, SheetTrigger,
} from "@/components/ui/sheet";
import type { TopicSlug } from "@/lib/site";

export type NavTopic = {
  topic: TopicSlug;
  label: string;
  href: string;
};

export function SiteHeader({ topics }: { topics: NavTopic[] }) {
  const pathname = usePathname();
  const week = pathname.match(/\/(week-of-\d{4}-\d{2}-\d{2})\/?$/)?.[1];
  const links = [
    { href: week ? `/weekly/${week}/` : "/", label: "Overview", active: !pathname.startsWith("/topic/") },
    ...topics.map(({ topic, label, href }) => ({
      href: week ? `/topic/${topic}/${week}/` : href,
      label,
      active: pathname.startsWith(`/topic/${topic}/`),
    })),
  ];

  return (
    <header className="wide-shell">
      <a href="#main-content" className="sr-only focus:not-sr-only focus:absolute focus:z-10 focus:bg-background focus:p-3">
        Skip to content
      </a>
      <div className="flex items-center justify-between gap-2 border-b border-foreground py-4 md:border-border md:py-6">
        <Link href="/" aria-label="Weekly Frontier home">
          <BrandLogo className="w-[clamp(8rem,45vw,15rem)] md:w-72" priority />
        </Link>
        <div className="flex items-center sm:gap-1 md:gap-4">
          <div className="hidden md:block"><ThemeToggleButton /></div>
          <SubscribeMenu />
          <div className="md:hidden">
            <Sheet>
              <SheetTrigger asChild>
                <Button variant="ghost" size="icon" className="size-10" aria-label="Browse topics">
                  <Menu className="size-5" aria-hidden="true" />
                </Button>
              </SheetTrigger>
              <SheetContent aria-describedby={undefined} className="overflow-y-auto">
                <SheetHeader><SheetTitle className="section-kicker">Sections</SheetTitle></SheetHeader>
                <nav aria-label="Topics" className="grid px-5">
                  {links.map(({ href, label, active }) => (
                    <SheetClose key={label} asChild>
                      <Link href={href} aria-current={active ? "location" : undefined}
                        className="border-b py-3 font-serif text-2xl aria-[current]:text-brand">
                        {label}
                      </Link>
                    </SheetClose>
                  ))}
                </nav>
                <div className="flex items-center justify-between px-5 text-sm">
                  Appearance <ThemeToggleButton />
                </div>
              </SheetContent>
            </Sheet>
          </div>
        </div>
      </div>
      <nav aria-label="Sections" className="hidden items-center gap-9 border-b-2 border-foreground md:flex">
        {links.map(({ href, label, active }) => (
          <Link key={label} href={href} aria-current={active ? "location" : undefined}
            className="-mb-0.5 border-b-2 border-transparent py-3 text-sm font-medium hover:text-brand aria-[current]:border-brand aria-[current]:text-brand">
            {label}
          </Link>
        ))}
      </nav>
    </header>
  );
}
