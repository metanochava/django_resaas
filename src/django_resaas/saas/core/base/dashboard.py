from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied

from django_resaas.saas.core.base.permissions import isPermited
from django_resaas.saas.core.utils.api_response import fail
from django_resaas.organizations.models.entity_app import EntityApp


def is_module_active(entity_id, module_name):
    """Mesma verificação usada por TenantDashboardAPIView.initial() —
    extraída para função livre para ser reutilizada pelo motor de
    dashboards dinâmicos (saas/core/dashboards/), que não instancia
    esta classe (os widgets são resolvidos via provider registry, não
    via uma APIView por dashboard)."""

    if not module_name:
        return False

    from django_resaas.saas.core.entitlements import EntitlementContext, has_module

    return EntityApp.objects.filter(
        entity_id=entity_id,
        app__name=module_name,
        state="Active"
    ).exists() and has_module(EntitlementContext(entity_id=entity_id), module_name)


def apply_tenant_scope(request, qs, *, module_name):
    """Mesma lógica de TenantDashboardAPIView.apply_scope(), como
    função livre — ver ali para a explicação do scope=branch vs
    scope=entity."""

    scope = request.query_params.get("scope", "branch")

    if scope == "entity":
        consolidated_codename = f"view_consolidated_dashboard_{module_name}"

        if not isPermited(request=request, role=consolidated_codename):
            fail(
                request,
                "Sem permissão para consolidado da entity.",
                status=403
            )

        return qs.filter(entity_id=request.entity_id)

    return qs.filter(
        entity_id=request.entity_id,
        branch_id=request.branch_id
    )


class TenantDashboardAPIView(APIView):
    """
    Base para endpoints de agregação (dashboard).

    Estes endpoints NÃO são BaseAPIView/ModelViewSet, por isso não
    herdam a validação automática feita em BaseAPIView.initial()
    (contexto de tenant, módulo ativo, permissão). Replicamos aqui o
    mesmo comportamento manualmente.

    REST_FRAMEWORK.DEFAULT_PERMISSION_CLASSES está vazio neste
    projeto — sem isto, estes endpoints ficariam completamente
    abertos.

    Promovida para o core a partir de inventory/views/_dashboard_base.py
    (sales tinha uma cópia deliberadamente duplicada, para não
    acoplar sales<->inventory diretamente - ver CLAUDE.md "Inventory
    remains generic"/"Sales remains generic"). Viver aqui em
    django_resaas resolve isso correctamente: qualquer módulo de
    negócio (inventory, sales, saude, hr, ...) depende do core, nunca
    uns dos outros directamente.
    """

    # PROTECTED (explicit): a signed-in user; tenant, module and permission are
    # then enforced in initial() below
    permission_classes = (permissions.IsAuthenticated,)

    module_name = None
    permission_codename = None

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)

        if getattr(request, "tenant_context_error", None):
            # keep the original exception: it carries the stable code (e.g. resaas_context_expired)
            error = request.tenant_context_error
            raise error if isinstance(error, PermissionDenied) else PermissionDenied(str(error))

        if not getattr(request, "tenant_context", None):
            raise PermissionDenied("RESAAS context is required.")

        if not request.entity_id:
            return fail(request, "You are not associated with any entity.", status=403)

        if not self.module_name:
            return fail(request, "Module is not defined.", status=403)

        ativo = is_module_active(request.entity_id, self.module_name)

        if not ativo:
            return fail(request, f"Module '{self.module_name}' is not active.", status=403)

        if not self.permission_codename:
            return fail(request, "Permission is not defined for this action.", status=403)

        if not isPermited(request=request, role=self.permission_codename):
            return fail(request, "Unauthorized", status=403)

    # -----------------------------------------------------
    # 🔭 ESCOPO: branch (default, seguro) vs entity (consolidado)
    # -----------------------------------------------------

    def apply_scope(self, request, qs):
        """
        scope=branch (default): filtra por entity_id + branch_id.
        scope=entity: consolida a entity inteira — exige a permissão
        extra 'view_consolidated_dashboard_<module_name>'.

        O operador de caixa de uma branch não vê a faturação total da
        entity só por ter acesso ao dashboard.
        """

        return apply_tenant_scope(request, qs, module_name=self.module_name)

    # -----------------------------------------------------
    # 📅 PERÍODO OBRIGATÓRIO (evita varrer a tabela inteira)
    # -----------------------------------------------------

    def require_period(self, request):
        data_inicio = request.query_params.get("data_inicio")
        data_fim = request.query_params.get("data_fim")

        if not data_inicio or not data_fim:
            fail(
                request,
                "data_inicio e data_fim são obrigatórios.",
                status=400
            )

        return data_inicio, data_fim
