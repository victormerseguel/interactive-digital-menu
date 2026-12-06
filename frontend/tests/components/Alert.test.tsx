import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { Alert } from "@/components/ui/Alert";

describe("Alert", () => {
  it("uses role alert for errors and includes a textual label", () => {
    render(<Alert tone="error" title="Falhou">Detalhe</Alert>);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent("Erro: Falhou");
    expect(alert).toHaveTextContent("Detalhe");
  });

  it("uses role status for non-error messages", () => {
    render(<Alert tone="success" title="Salvo" />);
    expect(screen.getByRole("status")).toHaveTextContent("Sucesso: Salvo");
  });
});
