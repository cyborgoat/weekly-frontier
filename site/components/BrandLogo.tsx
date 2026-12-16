import { assetPath } from "@/lib/site";
import { cn } from "@/lib/utils";

type BrandLogoProps = {
  className?: string;
  priority?: boolean;
};

export function BrandLogo({ className, priority = false }: BrandLogoProps) {
  return (
    <span className={cn("relative block aspect-[7.6] overflow-hidden", className)}>
      {/* eslint-disable-next-line @next/next/no-img-element -- static export uses plain img for theme swap */}
      <img
        src={assetPath("/brand/weekly-frontier-logo.png")}
        alt="Weekly Frontier"
        width={640}
        height={214}
        className="absolute top-1/2 left-1/2 w-[109%] max-w-none -translate-1/2 dark:hidden"
        decoding="async"
        {...(priority ? { fetchPriority: "high" as const } : { loading: "lazy" as const })}
      />
      {/* eslint-disable-next-line @next/next/no-img-element -- static export uses plain img for theme swap */}
      <img
        src={assetPath("/brand/weekly-frontier-logo-dark.png")}
        alt="Weekly Frontier"
        width={640}
        height={214}
        className="absolute top-1/2 left-1/2 hidden w-[109%] max-w-none -translate-1/2 dark:block"
        decoding="async"
        {...(priority ? { fetchPriority: "high" as const } : { loading: "lazy" as const })}
      />
    </span>
  );
}
