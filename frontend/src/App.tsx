import ETT from "@/ETT.tsx";
import Menu from "./components/menu/Menu.tsx";
import { ThemeProvider } from "@/components/menu/theme-provider";
import { Routes, Route, useLocation } from "react-router-dom";
import Docs from "./pages/Docs.tsx";
import Ensemble from "./pages/Ensemble.tsx";
import { AnimatePresence, motion } from "framer-motion";
import { Toaster } from "@/components/ui/sonner";
import StaticMapPage from "./pages/Map.tsx";

const AnimatedPage = ({ children }: { children: React.ReactNode }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -20 }}
    transition={{ duration: 0.3, ease: "easeInOut" }}
  >
    {children}
  </motion.div>
);

function App() {
  const location = useLocation();

  return (
    <>
      <ThemeProvider defaultTheme="dark" storageKey="vite-ui-theme">
        <Toaster richColors expand={true} />
        <Menu />
        <AnimatePresence mode="wait">
          <Routes location={location} key={location.pathname}>
            <Route
              path="/"
              element={
                <AnimatedPage>
                  <ETT />
                </AnimatedPage>
              }
            />
            <Route
              path="/docs"
              element={
                <AnimatedPage>
                  <Docs />
                </AnimatedPage>
              }
            />
            <Route
              path="/ensemble"
              element={
                <AnimatedPage>
                  <Ensemble />
                </AnimatedPage>
              }
            />
            <Route path="/map" element={<StaticMapPage />} />
          </Routes>
        </AnimatePresence>
      </ThemeProvider>
    </>
  );
}

export default App;
