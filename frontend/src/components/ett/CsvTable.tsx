import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { motion } from "framer-motion";
import type { ShipData } from "@/types";

interface CsvTableProps {
  data: ShipData[];
}

function CsvTable({ data }: CsvTableProps) {
  if (!data || data.length === 0) return null;

  const headers = data[0] ? Object.keys(data[0]) : [];

  return (
    <motion.div
      className="w-full flex justify-center"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.5 }}
    >
      <div className="w-full max-w-7xl mt-24">
        <h3 className="text-xl font-bold mb-2">CSV Data Preview</h3>
        <div className="overflow-x-auto rounded-lg border">
          <Table>
            <TableHeader>
              <TableRow>
                {headers.map((header, index) => (
                  <TableHead key={index}>{header}</TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {data.map((row, rowIndex) => (
                <TableRow key={rowIndex}>
                  {headers.map((header) => (
                    <TableCell
                      key={`${rowIndex}-${header}`}
                      className="whitespace-nowrap"
                    >
                      {/* Sicherer Zugriff auf den Zellwert und Fallback auf einen leeren String */}
                      {String(row[header as keyof ShipData] ?? "")}
                    </TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </div>
    </motion.div>
  );
}

export default CsvTable;
