import { asset } from "@/lib/api";

export const components: {
  title: string;
  href: string;
  description: string;
}[] = [
  {
    title: "Bremerhaven-Hamburg original",
    href: asset("reports/bremerhaven_hamburg_original.html"),
    description:
      "The original, unprocessed data for the Bremerhaven-Hamburg route.",
  },
  {
    title: "Bremerhaven-Hamburg cleaned",
    href: asset("reports/bremerhaven_hamburg_cleaned.html"),
    description:
      "Data for the Bremerhaven-Hamburg route after cleaning and preprocessing.",
  },
  {
    title: "Bremerhaven-Hamburg comparisson",
    href: asset("reports/bremerhaven_hamburg_comparison.html"),
    description:
      "A comparison of the original and cleaned data for the Bremerhaven-Hamburg route.",
  },
  {
    title: "Felixstowe-Rotterdam original",
    href: asset("reports/felixstowe_rotterdam_original.html"),
    description:
      "The original, unprocessed data for the Felixstowe-Rotterdam route.",
  },
  {
    title: "Felixstowe-Rotterdam cleaned",
    href: asset("reports/felixstowe_rotterdam_cleaned.html"),
    description:
      "Data for the Felixstowe-Rotterdam route after cleaning and preprocessing.",
  },
  {
    title: "Felixstowe-Rotterdam comparisson",
    href: asset("reports/felixstowe_rotterdam_comparison.html"),
    description:
      "A comparison of the original and cleaned data for the Felixstowe-Rotterdam route.",
  },
];
