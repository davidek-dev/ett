"use client";
import "../../styles/index.css";
import { Link } from "react-router-dom";
import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  NavigationMenuTrigger,
} from "@/components/ui/navigation-menu";
import { ModeToggle } from "@/components/menu/mode-toggle";
import { useTheme } from "@/hooks/use-theme";
import { useState, useEffect } from "react";
import logoLight from "../../assets/ETTLogo_transparent.svg";
import logoDark from "../../assets/ETTLogo_transparent_weiß.svg";
import { components } from "./menu-data";
import { ListItem } from "./ListItem";
import { usePredictionContext } from "@/hooks/usePredictionContext";
import { useNavigate } from "react-router-dom";
import { handleViewMap } from "@/lib/handleViewMap";
import { toast } from "sonner";
import { asset } from "@/lib/api";

export default function Menu() {
  const { theme } = useTheme();
  const [isDark, setIsDark] = useState(theme === "dark");
  const { csvData, prediction, routeLabel } = usePredictionContext();
  const navigate = useNavigate();

  useEffect(() => {
    const isSystemDark = window.matchMedia(
      "(prefers-color-scheme: dark)"
    ).matches;
    setIsDark(theme === "dark" || (theme === "system" && isSystemDark));
  }, [theme]);

  const logoSrc = isDark ? logoDark : logoLight;

  const handleMapNavigation = () => {
    handleViewMap(navigate, prediction, routeLabel, csvData || []);
  };

  const handleEnsembleNavigation = () => {
    if (!prediction) {
      toast.info("No prediction data available", {
        description: "Please upload a CSV file and run a prediction first.",
      });
    } else {
      navigate("/ensemble");
    }
  };

  return (
    <header className="relative z-50 flex w-full items-center justify-between bg-background p-4 transition-colors duration-300">
      <Link to="/">
        <img src={logoSrc} alt="Logo" className="h-14 w-14" />
      </Link>

      <div className="flex-grow flex justify-center">
        <NavigationMenu>
          <NavigationMenuList className="gap-2">
            <NavigationMenuItem>
              <NavigationMenuTrigger>Home</NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid gap-3 p-6 md:w-[400px] lg:w-[600px] lg:grid-cols-[.75fr_1fr]">
                  <li className="row-span-3">
                    <NavigationMenuLink asChild>
                      <a
                        className="from-muted/50 to-muted flex h-full w-full select-none flex-col justify-end rounded-md bg-gradient-to-b p-6 no-underline outline-none focus:shadow-md"
                        href="https://github.com/davidek-dev/ett"
                        target="_blank"
                        rel="noreferrer"
                      >
                        <div className="mt-4 mb-2 text-xl text-accent font-medium">
                          Travel Time Predictor
                        </div>
                        <p className="text-sm leading-tight text-background">
                          A machine learning based web application for
                          calculating estimated travel times based on historical
                          AIS data.
                          <br /> → Source code on GitHub
                        </p>
                      </a>
                    </NavigationMenuLink>
                  </li>
                  <ListItem
                    className="hover:text-accent-foreground"
                    href={asset("backlog_predict_ETT.pdf")}
                    title="Our Task Description"
                  >
                    This Project is part of the project based learning in the
                    Course "Software Development" at the University of
                    Technology Hamburg. Here you can find our detailed task
                    description and the project requirements.
                  </ListItem>
                  <ListItem href={asset("docs")} title="Installation & FAQ">
                    How to install dependencies, deal with common issues, and
                    find answers to frequently asked questions.
                  </ListItem>
                 
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuTrigger>Data Reports</NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[400px] gap-3 p-4 md:w-[500px] md:grid-cols-2 lg:w-[800px] lg:h-[360px]">
                  {components.map((component) => (
                    <ListItem
                      key={component.title}
                      title={component.title}
                      href={component.href}
                    >
                      {component.description}
                    </ListItem>
                  ))}
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuTrigger>Analysis</NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[300px] gap-3 p-4 md:w-[400px]">
                  <ListItem
                    onClick={handleEnsembleNavigation}
                    title="Ensemble Metrics"
                    className="cursor-pointer"
                  >
                    See how our ensemble model performs and individual
                    parameters benchmarks.
                  </ListItem>
                  <ListItem
                    onClick={handleMapNavigation}
                    title="Map Visualization"
                    className="cursor-pointer"
                  >
                    See a detailed map visualization based on your provided
                    data.
                  </ListItem>
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>
          </NavigationMenuList>
        </NavigationMenu>
      </div>

      <ModeToggle />
    </header>
  );
}
