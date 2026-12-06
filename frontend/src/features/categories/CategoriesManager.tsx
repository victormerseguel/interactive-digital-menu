"use client";

import { useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { EmptyState } from "@/components/ui/EmptyState";
import { CheckboxField, TextAreaField, TextField } from "@/components/ui/Field";
import { LiveRegion } from "@/components/ui/LiveRegion";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { ReorderButtons } from "@/components/ui/ReorderButtons";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useSession } from "@/features/admin/SessionContext";
import { useAsync } from "@/hooks/useAsync";
import { ApiError } from "@/services/api";
import { categoriesService, move } from "@/services/catalog";
import type { Category } from "@/types/api";

interface FormState {
  name: string;
  description: string;
  isActive: boolean;
}

const emptyForm: FormState = { name: "", description: "", isActive: true };

function CategoryForm({
  initial,
  submitLabel,
  onSubmit,
  onCancel,
}: {
  initial: FormState;
  submitLabel: string;
  onSubmit: (values: FormState) => Promise<void>;
  onCancel?: () => void;
}) {
  const [values, setValues] = useState(initial);
  const [error, setError] = useState<string>();
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (submitting) return;
    if (!values.name.trim()) {
      setError("Informe o nome da categoria.");
      return;
    }
    setSubmitting(true);
    setError(undefined);
    try {
      await onSubmit(values);
      if (!onCancel) setValues(emptyForm);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível salvar.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-4">
      <TextField
        label="Nome"
        value={values.name}
        maxLength={80}
        onChange={(e) => setValues({ ...values, name: e.target.value })}
        error={error}
        required
      />
      <TextAreaField
        label="Descrição (opcional)"
        value={values.description}
        maxLength={500}
        rows={2}
        onChange={(e) => setValues({ ...values, description: e.target.value })}
      />
      <CheckboxField
        label="Categoria ativa"
        hint="Categorias inativas e seus produtos não aparecem no cardápio público."
        checked={values.isActive}
        onChange={(e) => setValues({ ...values, isActive: e.target.checked })}
      />
      <div className="flex flex-wrap gap-2">
        <Button type="submit" loading={submitting} loadingText="Salvando…">
          {submitLabel}
        </Button>
        {onCancel ? (
          <Button variant="secondary" onClick={onCancel}>
            Cancelar
          </Button>
        ) : null}
      </div>
    </form>
  );
}

export function CategoriesManager() {
  const { can } = useSession();
  const canManage = can("manage_categories");
  const { data: categories, error, loading, setData, reload } = useAsync(() => categoriesService.list());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [toDelete, setToDelete] = useState<Category | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [feedback, setFeedback] = useState<{ tone: "success" | "error"; text: string } | null>(null);
  const [announcement, setAnnouncement] = useState("");
  const [reordering, setReordering] = useState(false);

  async function handleCreate(values: FormState) {
    const created = await categoriesService.create({
      name: values.name.trim(),
      description: values.description.trim() || null,
      is_active: values.isActive,
    });
    setData((current) => [...(current ?? []), created]);
    setFeedback({ tone: "success", text: `Categoria “${created.name}” criada.` });
  }

  async function handleUpdate(category: Category, values: FormState) {
    const updated = await categoriesService.update(category.id, {
      name: values.name.trim(),
      description: values.description.trim() || null,
      is_active: values.isActive,
    });
    setData((current) => (current ?? []).map((c) => (c.id === updated.id ? updated : c)));
    setEditingId(null);
    setFeedback({ tone: "success", text: `Categoria “${updated.name}” atualizada.` });
  }

  async function handleMove(index: number, direction: -1 | 1) {
    if (!categories) return;
    const previous = categories;
    const next = move(categories, index, direction);
    setData(next);
    setReordering(true);
    try {
      await categoriesService.reorder(next.map((c) => c.id));
      const moved = next[index + direction];
      setAnnouncement(`${moved?.name} movida para a posição ${index + direction + 1} de ${next.length}.`);
    } catch (err) {
      setData(previous);
      setFeedback({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível reordenar." });
    } finally {
      setReordering(false);
    }
  }

  async function handleToggle(category: Category) {
    try {
      const updated = await categoriesService.update(category.id, { is_active: !category.is_active });
      setData((current) => (current ?? []).map((c) => (c.id === updated.id ? updated : c)));
      setFeedback({ tone: "success", text: `Categoria “${updated.name}” ${updated.is_active ? "ativada" : "desativada"}.` });
    } catch (err) {
      setFeedback({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível alterar." });
    }
  }

  async function handleDelete() {
    if (!toDelete) return;
    setDeleting(true);
    try {
      await categoriesService.remove(toDelete.id);
      setData((current) => (current ?? []).filter((c) => c.id !== toDelete.id));
      setFeedback({ tone: "success", text: `Categoria “${toDelete.name}” excluída.` });
    } catch (err) {
      setFeedback({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível excluir." });
    } finally {
      setDeleting(false);
      setToDelete(null);
    }
  }

  return (
    <div>
      <PageHeader
        title="Categorias"
        description="Organize os produtos do cardápio. A ordem definida aqui é usada no filtro do cardápio público."
      />
      <LiveRegion message={announcement} />
      {feedback ? (
        <Alert tone={feedback.tone} title={feedback.tone === "success" ? "Pronto" : "Algo deu errado"} className="mb-4">
          {feedback.text}
        </Alert>
      ) : null}

      <div className="grid gap-6 lg:grid-cols-[1fr_22rem]">
        <section aria-labelledby="categories-list-heading">
          <h2 id="categories-list-heading" className="sr-only">
            Lista de categorias
          </h2>
          {loading && !categories ? <LoadingState /> : null}
          {error ? (
            <Alert tone="error" title="Erro ao carregar">
              {error}{" "}
              <button type="button" className="underline" onClick={() => void reload()}>
                Tentar novamente
              </button>
            </Alert>
          ) : null}
          {categories && categories.length === 0 ? (
            <EmptyState title="Nenhuma categoria cadastrada" description="Crie a primeira categoria para começar a cadastrar produtos." />
          ) : null}
          {categories && categories.length > 0 ? (
            <ol className="space-y-3">
              {categories.map((category, index) => (
                <li key={category.id} className="rounded-xl border border-border bg-surface p-4">
                  {editingId === category.id ? (
                    <CategoryForm
                      initial={{ name: category.name, description: category.description ?? "", isActive: category.is_active }}
                      submitLabel="Salvar alterações"
                      onSubmit={(values) => handleUpdate(category, values)}
                      onCancel={() => setEditingId(null)}
                    />
                  ) : (
                    <div className="flex flex-wrap items-center gap-4">
                      {canManage ? (
                        <ReorderButtons
                          itemLabel={category.name}
                          isFirst={index === 0}
                          isLast={index === categories.length - 1}
                          disabled={reordering}
                          onMove={(direction) => void handleMove(index, direction)}
                        />
                      ) : null}
                      <div className="min-w-0 flex-1">
                        <p className="font-semibold">
                          <span className="sr-only">Posição {index + 1}: </span>
                          {category.name}
                        </p>
                        {category.description ? <p className="text-sm text-ink-muted">{category.description}</p> : null}
                      </div>
                      <StatusBadge tone={category.is_active ? "success" : "neutral"}>
                        {category.is_active ? "Ativa" : "Inativa"}
                      </StatusBadge>
                      {canManage ? (
                        <div className="flex flex-wrap gap-2">
                          <Button variant="secondary" onClick={() => setEditingId(category.id)} aria-label={`Editar ${category.name}`}>
                            Editar
                          </Button>
                          <Button
                            variant="secondary"
                            onClick={() => void handleToggle(category)}
                            aria-label={`${category.is_active ? "Desativar" : "Ativar"} ${category.name}`}
                          >
                            {category.is_active ? "Desativar" : "Ativar"}
                          </Button>
                          <Button variant="ghost" className="text-danger" onClick={() => setToDelete(category)} aria-label={`Excluir ${category.name}`}>
                            Excluir
                          </Button>
                        </div>
                      ) : null}
                    </div>
                  )}
                </li>
              ))}
            </ol>
          ) : null}
        </section>

        {canManage ? (
          <section aria-labelledby="new-category-heading" className="h-fit rounded-xl border border-border bg-surface p-5">
            <h2 id="new-category-heading" className="mb-4 text-lg font-semibold">
              Nova categoria
            </h2>
            <CategoryForm initial={emptyForm} submitLabel="Criar categoria" onSubmit={handleCreate} />
          </section>
        ) : (
          <Alert tone="info" title="Somente leitura">
            Seu perfil pode consultar as categorias, mas não alterá-las.
          </Alert>
        )}
      </div>

      <ConfirmDialog
        open={toDelete !== null}
        title="Excluir categoria?"
        description={`A categoria “${toDelete?.name ?? ""}” será excluída. Categorias com produtos não podem ser excluídas.`}
        confirmLabel="Excluir"
        busy={deleting}
        onConfirm={() => void handleDelete()}
        onCancel={() => setToDelete(null)}
      />
    </div>
  );
}
