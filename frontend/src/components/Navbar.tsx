"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import QuotaBadge from "./QuotaBadge";

const NAV_ITEMS = [
  { href: "/translate", label: "Translate" },
  { href: "/history", label: "History" },
];

export function Wordmark({ className = "" }: { className?: string }) {
  return (
    <span className={`width-condensed text-[22px] font-extrabold uppercase leading-none tracking-[0.04em] ${className}`}>
      Transly
    </span>
  );
}

export default function Navbar() {
  const { user, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  return (
    <header className="on-rebate sticky top-0 z-20 bg-rebate text-on-rebate">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-5 px-4 sm:h-16 sm:flex-nowrap sm:gap-10 sm:px-8">
        <Wordmark className="flex h-14 items-center sm:h-auto" />
        <nav
          className="order-last -mx-1 flex h-11 w-full items-stretch border-t border-rebate-line sm:order-none sm:mx-0 sm:h-full sm:w-auto sm:border-0"
          aria-label="Main"
        >
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={`flex items-center px-2.5 text-[15px] transition-colors sm:px-3.5 ${
                  active
                    ? "text-on-rebate shadow-[inset_0_-3px_0_#D3262E]"
                    : "text-on-rebate-muted hover:text-on-rebate"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="ml-auto flex items-center gap-4 sm:gap-6">
          {user && <QuotaBadge user={user} />}
          <button
            onClick={() => {
              if (!confirm("Are you sure you want to log out?")) return;
              logout();
              router.replace("/login");
            }}
            className="text-[15px] text-on-rebate-muted transition-colors hover:text-on-rebate"
          >
            Log out
          </button>
        </div>
      </div>
    </header>
  );
}
