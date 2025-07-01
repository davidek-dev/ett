import * as React from "react";
import { Link } from "react-router-dom";
import { NavigationMenuLink } from "@/components/ui/navigation-menu";

export function ListItem({
  title,
  children,
  href,
  ...props
}: React.ComponentPropsWithoutRef<"li"> & { href: string; title: string }) {
  const isExternal =
    href.startsWith("http") || href.endsWith(".html") || href.endsWith(".pdf");

  const linkContent = (
    <div className="block select-none space-y-1 rounded-md p-3 leading-none no-underline outline-none transition-colors hover:bg-accent hover:text-accent-foreground focus:bg-accent focus:text-accent-foreground">
      <div className="text-lg font-medium leading-none">{title}</div>
      <p className="line-clamp-5 text-sm leading-snug text-foreground/70">
        {children}
      </p>
    </div>
  );

  return (
    <li {...props}>
      <NavigationMenuLink asChild>
        {isExternal ? (
          <a href={href} target="_blank" rel="noopener noreferrer">
            {linkContent}
          </a>
        ) : (
          <Link to={href}>{linkContent}</Link>
        )}
      </NavigationMenuLink>
    </li>
  );
}
