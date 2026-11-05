"""
Адаптеры внешнего меню → BaseNomenclatureModel (формат /api/1/nomenclature):

- /api/2/menu/by_id → itemCategories (v2)
- /api/menu/v3/by_id → products + itemsGroups + modifiers (v3)

external_menu_to_nomenclature() сам выбирает путь по ключам ответа.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Set, Union

from .models import (
    BaseMenuByIdModel,
    BaseMenuByIdV3Model,
    BaseNomenclatureModel,
    NomenclatureGroupModel,
    NProductCategoriesModel,
    NProductModel,
    NPGroupModifierModel,
    NPModifierModel,
    NPSizePriceModel,
    NPSPPriceModel,
    NSizeModel,
)


def _as_dict(obj: Any) -> Any:
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump(by_alias=False, mode="json")
    if hasattr(obj, "dict"):
        return obj.dict()
    return obj


def _str_or_none(value: Any) -> Optional[str]:
    if value is None or value == "":
        return None
    return str(value)


def _float_or_none(value: Any) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _int_or(value: Any, default: int = 0) -> int:
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes")
    return bool(value)


def _first_restriction(raw: Any) -> Dict[str, Any]:
    data = _as_dict(raw)
    if data is None:
        return {}
    if isinstance(data, list):
        return _as_dict(data[0]) if data else {}
    return data if isinstance(data, dict) else {}


def _pick_price(prices: Any, organization_id: Optional[str]) -> float:
    items = _as_dict(prices)
    if items is None:
        return 0.0
    if isinstance(items, dict):
        items = [items]
    if not isinstance(items, list):
        return 0.0

    org = _str_or_none(organization_id)
    fallback = 0.0
    for raw in items:
        p = _as_dict(raw) or {}
        price_val = _float_or_none(p.get("price"))
        if price_val is None:
            continue
        if fallback == 0.0:
            fallback = price_val
        org_id = _str_or_none(p.get("organization_id") or p.get("organizationId"))
        orgs = p.get("organizations") or []
        orgs_norm = {_str_or_none(x) for x in orgs if x is not None}
        if org and (org_id == org or org in orgs_norm):
            return price_val
    return fallback


def _nutrition_map(size_or_item: Any) -> Dict[str, Optional[float]]:
    raw = _as_dict(size_or_item) or {}
    n = raw.get("nutrition_per_hundred_grams") or raw.get("nutritionPerHundredGrams")
    if n is None:
        n = raw.get("nutritions")
    n = _as_dict(n)
    if isinstance(n, list):
        n = _as_dict(n[0]) if n else {}
    if not isinstance(n, dict):
        return {}
    return {
        "fats": _float_or_none(n.get("fats") or n.get("fat")),
        "proteins": _float_or_none(n.get("proteins") or n.get("protein")),
        "carbs": _float_or_none(n.get("carbs") or n.get("carbohydrates")),
        "energy": _float_or_none(n.get("energy") or n.get("calories")),
    }


def _tag_names(tags: Any) -> List[str]:
    out: List[str] = []
    for t in tags or []:
        td = _as_dict(t)
        if isinstance(td, dict):
            name = td.get("name")
            if name:
                out.append(str(name))
        elif isinstance(t, str):
            out.append(t)
    return out


def _image_links(*candidates: Any) -> List[str]:
    links: List[str] = []
    for c in candidates:
        if not c:
            continue
        if isinstance(c, list):
            for x in c:
                if x:
                    links.append(str(x))
        else:
            links.append(str(c))
    # unique preserve order
    seen: Set[str] = set()
    uniq: List[str] = []
    for link in links:
        if link not in seen:
            seen.add(link)
            uniq.append(link)
    return uniq


def _is_menu_v3_payload(root: Dict[str, Any]) -> bool:
    if root.get("items_groups") is not None or root.get("itemsGroups") is not None:
        return True
    if (root.get("products") is not None) and not (
        root.get("item_categories") or root.get("itemCategories")
    ):
        return True
    return False


def menu_v3_to_nomenclature(
    menu: Union[BaseMenuByIdV3Model, dict, Any],
    organization_id: Optional[str] = None,
) -> BaseNomenclatureModel:
    """
    /api/menu/v3/by_id → BaseNomenclatureModel.

    Витрина: itemsGroups[].items (name/price), индекс: products[] (sku/measureUnit),
    модификаторы: modifiers[] + ссылки modifierGroups[].items[].id.
    organization_id зарезервирован для совместимости API (в v3 цена уже в sizePrices.price).
    """
    del organization_id  # цена в v3 уже развёрнута в sizePrices[].price
    if isinstance(menu, BaseMenuByIdV3Model):
        model = menu
    else:
        model = BaseMenuByIdV3Model.model_validate(_as_dict(menu) or {})

    product_index = model.products_by_id()
    groups: List[NomenclatureGroupModel] = []
    products: List[NProductModel] = []
    sizes_by_id: Dict[str, NSizeModel] = {}
    product_ids: Set[str] = set()
    group_ids: Set[str] = set()

    product_categories: List[NProductCategoriesModel] = []
    for pc in model.product_categories or []:
        pcd = _as_dict(pc) or {}
        pc_id = _str_or_none(pcd.get("id") if isinstance(pcd, dict) else getattr(pc, "id", None))
        if not pc_id:
            continue
        name = pcd.get("name") if isinstance(pcd, dict) else getattr(pc, "name", None)
        is_del = pcd.get("is_deleted", pcd.get("isDeleted")) if isinstance(pcd, dict) else getattr(pc, "is_deleted", False)
        product_categories.append(
            NProductCategoriesModel(
                id=pc_id,
                name=name or pc_id,
                isDeleted=_bool(is_del, False),
            )
        )

    def add_group(*, gid: str, name: str, order: int = 0, is_group_modifier: bool = False):
        if gid in group_ids:
            return
        group_ids.add(gid)
        groups.append(
            NomenclatureGroupModel(
                id=gid,
                name=name or gid,
                description="",
                imageLinks=[],
                parentGroup=None,
                order=order,
                isIncludedInMenu=True,
                isGroupModifier=is_group_modifier,
                isDeleted=False,
                code=None,
                additionalInfo=None,
                tags=None,
                seoDescription=None,
                seoText=None,
                seoKeywords=None,
                seoTitle=None,
            )
        )

    def add_modifier_product(mod_raw: Any):
        mod = _as_dict(mod_raw) or {}
        mid = _str_or_none(mod.get("id"))
        if not mid or mid in product_ids:
            return
        product_ids.add(mid)
        sizes_raw = mod.get("size_prices") or mod.get("sizePrices") or []
        size_prices: List[NPSizePriceModel] = []
        weight = _float_or_none(mod.get("weight"))
        nutr: Dict[str, Optional[float]] = {}
        images = _image_links(mod.get("button_image_url") or mod.get("buttonImageUrl"))

        for size in [_as_dict(s) or {} for s in sizes_raw]:
            size_id = _str_or_none(
                size.get("size_id") or size.get("sizeId") or size.get("menuItemSizeId")
            )
            size_name = size.get("size_name") or size.get("sizeName") or "Стандарт"
            is_default = _bool(size.get("is_default") or size.get("isDefault"), True)
            price = _float_or_none(size.get("price")) or 0.0
            if size_id and size_id not in sizes_by_id:
                sizes_by_id[size_id] = NSizeModel(
                    id=size_id,
                    name=str(size_name),
                    priority=1 if is_default else 2,
                    isDefault=is_default,
                )
            size_prices.append(
                NPSizePriceModel(
                    sizeId=size_id,
                    price=NPSPPriceModel(
                        currentPrice=price,
                        isIncludedInMenu=not _bool(mod.get("is_hidden") or mod.get("isHidden")),
                        nextPrice=None,
                        nextIncludedInMenu=False,
                        nextDatePrice=None,
                    ),
                )
            )
            if weight is None:
                weight = _float_or_none(size.get("weight"))
            if not nutr:
                nutr = _nutrition_map({"nutritions": size.get("nutritions") or mod.get("nutritions")})

        if not size_prices:
            size_prices = [
                NPSizePriceModel(
                    sizeId=None,
                    price=NPSPPriceModel(
                        currentPrice=0.0,
                        isIncludedInMenu=True,
                        nextPrice=None,
                        nextIncludedInMenu=False,
                        nextDatePrice=None,
                    ),
                )
            ]

        products.append(
            NProductModel(
                id=mid,
                code=_str_or_none(mod.get("sku")),
                name=mod.get("name") or mid,
                description=mod.get("description") or "",
                type="Modifier",
                orderItemType="Modifier",
                measureUnit="порц",
                splittable=False,
                sizePrices=size_prices,
                modifiers=[],
                groupModifiers=[],
                imageLinks=images,
                doNotPrintInCheque=False,
                parentGroup=None,
                order=0,
                fullNameEnglish=None,
                useBalanceForSell=False,
                canSetOpenPrice=False,
                groupId=None,
                productCategoryId=_str_or_none(
                    mod.get("product_category_id") or mod.get("productCategoryId")
                ),
                weight=weight,
                fatAmount=nutr.get("fats"),
                proteinsAmount=nutr.get("proteins"),
                energyAmount=nutr.get("energy"),
                carbohydratesAmount=nutr.get("carbs"),
                fatFullAmount=None,
                proteinsFullAmount=None,
                carbohydratesFullAmount=None,
                energyFullAmount=None,
                isDeleted=_bool(mod.get("is_hidden") or mod.get("isHidden")),
                tags=_tag_names(mod.get("tags")),
                additionalInfo=None,
                seoDescription=None,
                seoText=None,
                seoKeywords=None,
                seoTitle=None,
                modifierSchemaId=None,
                modifierSchemaName=None,
            )
        )

    for mod in model.modifiers or []:
        add_modifier_product(mod)

    for order_idx, group in enumerate(model.items_groups or []):
        gid = group.id
        add_group(gid=gid, name=group.name or gid, order=order_idx)

        for item in group.items or []:
            pid = item.product_id
            if not pid or pid in product_ids:
                continue
            product_ids.add(pid)
            meta = product_index.get(pid)

            size_prices: List[NPSizePriceModel] = []
            image_links: List[str] = []
            weight = None
            nutr: Dict[str, Optional[float]] = {}
            group_modifiers: List[NPGroupModifierModel] = []

            sizes_sorted = sorted(
                list(item.size_prices or []),
                key=lambda s: (0 if s.is_default else 1),
            )
            for size in sizes_sorted:
                size_id = _str_or_none(size.size_id or size.menu_item_size_id)
                size_name = size.size_name or "Стандарт"
                price = _float_or_none(size.price) or 0.0
                is_default = _bool(size.is_default, False)
                if size_id and size_id not in sizes_by_id:
                    sizes_by_id[size_id] = NSizeModel(
                        id=size_id,
                        name=str(size_name),
                        priority=1 if is_default else 2,
                        isDefault=is_default,
                    )
                size_prices.append(
                    NPSizePriceModel(
                        sizeId=size_id,
                        price=NPSPPriceModel(
                            currentPrice=price,
                            isIncludedInMenu=True,
                            nextPrice=None,
                            nextIncludedInMenu=False,
                            nextDatePrice=None,
                        ),
                    )
                )
                image_links.extend(_image_links(size.button_image_url))
                if weight is None:
                    weight = _float_or_none(size.weight)
                if not nutr and size.nutritions:
                    nutr = _nutrition_map({"nutritions": size.nutritions})

            if not size_prices:
                size_prices = [
                    NPSizePriceModel(
                        sizeId=None,
                        price=NPSPPriceModel(
                            currentPrice=0.0,
                            isIncludedInMenu=True,
                            nextPrice=None,
                            nextIncludedInMenu=False,
                            nextDatePrice=None,
                        ),
                    )
                ]

            for mg in item.modifier_groups or []:
                mg_id = _str_or_none(mg.id)
                if not mg_id:
                    continue
                add_group(
                    gid=mg_id,
                    name=mg.name or mg_id,
                    order=1000 + order_idx,
                    is_group_modifier=True,
                )
                children: List[NPModifierModel] = []
                for ref in mg.items or []:
                    child_id = _str_or_none(ref.id)
                    if not child_id:
                        continue
                    # ensure modifier product exists
                    if child_id not in product_ids and child_id in model.modifiers_by_id():
                        add_modifier_product(model.modifiers_by_id()[child_id])
                    restr = mg.restrictions
                    children.append(
                        NPModifierModel(
                            id=child_id,
                            defaultAmount=int(restr.by_default or 0) if restr and restr.by_default else 0,
                            minAmount=int(restr.min_quantity or 0) if restr and restr.min_quantity else 0,
                            maxAmount=int(restr.max_quantity or 0) if restr and restr.max_quantity else 0,
                            required=bool(restr and (restr.min_quantity or 0) > 0),
                            hideIfDefaultAmount=False,
                            splittable=False,
                            freeOfChargeAmount=int(restr.free_quantity or 0) if restr and restr.free_quantity else 0,
                        )
                    )
                restr = mg.restrictions
                group_modifiers.append(
                    NPGroupModifierModel(
                        id=mg_id,
                        minAmount=int(restr.min_quantity or 0) if restr and restr.min_quantity else 0,
                        maxAmount=int(restr.max_quantity or 0) if restr and restr.max_quantity else 0,
                        required=bool(restr and (restr.min_quantity or 0) > 0),
                        childModifiersHaveMinMaxRestrictions=True,
                        childModifiers=children,
                        hideIfDefaultAmount=False,
                        defaultAmount=0,
                        splittable=False,
                        freeOfChargeAmount=0,
                    )
                )

            products.append(
                NProductModel(
                    id=pid,
                    code=_str_or_none(
                        (sizes_sorted[0].sku if sizes_sorted and sizes_sorted[0].sku else None)
                        or (meta.sku if meta else None)
                    ),
                    name=item.name or (meta.sku if meta else None) or pid,
                    description=item.description or "",
                    type="dish",
                    orderItemType=(meta.order_item_type if meta and meta.order_item_type else "Product"),
                    measureUnit=(meta.measure_unit if meta and meta.measure_unit else "порц"),
                    splittable=False,
                    sizePrices=size_prices,
                    modifiers=[],
                    groupModifiers=group_modifiers,
                    imageLinks=_image_links(*image_links),
                    doNotPrintInCheque=False,
                    parentGroup=gid,
                    order=0,
                    fullNameEnglish=None,
                    useBalanceForSell=False,
                    canSetOpenPrice=False,
                    groupId=gid,
                    productCategoryId=meta.product_category_id if meta else None,
                    weight=weight,
                    fatAmount=nutr.get("fats"),
                    proteinsAmount=nutr.get("proteins"),
                    energyAmount=nutr.get("energy"),
                    carbohydratesAmount=nutr.get("carbs"),
                    fatFullAmount=None,
                    proteinsFullAmount=None,
                    carbohydratesFullAmount=None,
                    energyFullAmount=None,
                    isDeleted=False,
                    tags=None,
                    additionalInfo=None,
                    seoDescription=None,
                    seoText=None,
                    seoKeywords=None,
                    seoTitle=None,
                    modifierSchemaId=None,
                    modifierSchemaName=None,
                )
            )

    return BaseNomenclatureModel(
        groups=groups,
        productCategories=product_categories,
        products=products,
        sizes=list(sizes_by_id.values()),
        revision=0,
    )


def external_menu_to_nomenclature(
    menu: Union[BaseMenuByIdModel, BaseMenuByIdV3Model, dict, Any],
    organization_id: Optional[str] = None,
) -> BaseNomenclatureModel:
    """
    Преобразует ответ внешнего меню (v2 или v3) в BaseNomenclatureModel.

    :param menu: модель или dict ответа iiko
    :param organization_id: id точки для выбора цены (актуально для v2)
    """
    if isinstance(menu, BaseMenuByIdV3Model):
        return menu_v3_to_nomenclature(menu, organization_id=organization_id)

    root = _as_dict(menu) or {}
    if _is_menu_v3_payload(root):
        return menu_v3_to_nomenclature(root, organization_id=organization_id)

    categories = root.get("item_categories") or root.get("itemCategories") or []

    groups: List[NomenclatureGroupModel] = []
    products: List[NProductModel] = []
    sizes_by_id: Dict[str, NSizeModel] = {}
    product_ids: Set[str] = set()
    group_ids: Set[str] = set()

    # Категории продуктов из корня ответа
    product_categories: List[NProductCategoriesModel] = []
    for pc in root.get("product_categories") or root.get("productCategories") or []:
        pcd = _as_dict(pc) or {}
        pc_id = _str_or_none(pcd.get("id"))
        if not pc_id:
            continue
        product_categories.append(
            NProductCategoriesModel(
                id=pc_id,
                name=pcd.get("name") or pc_id,
                isDeleted=_bool(pcd.get("is_deleted", pcd.get("isDeleted")), False),
            )
        )

    def add_group(
        *,
        gid: str,
        name: str,
        description: str = "",
        image_links: Optional[List[str]] = None,
        is_group_modifier: bool = False,
        is_deleted: bool = False,
        order: int = 0,
        code: Optional[str] = None,
    ):
        if gid in group_ids:
            return
        group_ids.add(gid)
        groups.append(
            NomenclatureGroupModel(
                id=gid,
                name=name or gid,
                description=description or "",
                imageLinks=image_links or [],
                parentGroup=None,
                order=order,
                isIncludedInMenu=not is_deleted,
                isGroupModifier=is_group_modifier,
                isDeleted=is_deleted,
                code=code,
                additionalInfo=None,
                tags=None,
                seoDescription=None,
                seoText=None,
                seoKeywords=None,
                seoTitle=None,
            )
        )

    def add_modifier_product(mod: Dict[str, Any]):
        mid = _str_or_none(mod.get("item_id") or mod.get("itemId"))
        if not mid or mid in product_ids:
            return
        product_ids.add(mid)
        price = _pick_price(mod.get("prices"), organization_id)
        nutr = _nutrition_map(mod)
        weight = _float_or_none(
            mod.get("portion_weight_grams") or mod.get("portionWeightGrams")
        )
        images = _image_links(
            mod.get("button_image_url") or mod.get("buttonImageUrl"),
            mod.get("button_image") or mod.get("buttonImage"),
        )
        products.append(
            NProductModel(
                id=mid,
                code=_str_or_none(mod.get("sku")),
                name=mod.get("name") or mid,
                description=mod.get("description") or "",
                type="Modifier",
                orderItemType="Modifier",
                measureUnit="порц",
                splittable=False,
                sizePrices=[
                    NPSizePriceModel(
                        sizeId=None,
                        price=NPSPPriceModel(
                            currentPrice=price,
                            isIncludedInMenu=not _bool(mod.get("is_hidden") or mod.get("isHidden")),
                            nextPrice=None,
                            nextIncludedInMenu=False,
                            nextDatePrice=None,
                        ),
                    )
                ],
                modifiers=[],
                groupModifiers=[],
                imageLinks=images,
                doNotPrintInCheque=False,
                parentGroup=None,
                order=0,
                fullNameEnglish=None,
                useBalanceForSell=False,
                canSetOpenPrice=False,
                groupId=None,
                productCategoryId=_str_or_none(
                    mod.get("product_category_id") or mod.get("productCategoryId")
                ),
                weight=weight,
                fatAmount=nutr.get("fats"),
                proteinsAmount=nutr.get("proteins"),
                energyAmount=nutr.get("energy"),
                carbohydratesAmount=nutr.get("carbs"),
                fatFullAmount=None,
                proteinsFullAmount=None,
                carbohydratesFullAmount=None,
                energyFullAmount=None,
                isDeleted=_bool(mod.get("is_hidden") or mod.get("isHidden")),
                tags=_tag_names(mod.get("tags")),
                additionalInfo=None,
                seoDescription=None,
                seoText=None,
                seoKeywords=None,
                seoTitle=None,
                modifierSchemaId=None,
                modifierSchemaName=None,
            )
        )

    for order_idx, cat_raw in enumerate(categories):
        cat = _as_dict(cat_raw) or {}
        cat_id = _str_or_none(cat.get("iiko_group_id") or cat.get("iikoGroupId") or cat.get("id"))
        if not cat_id:
            continue
        add_group(
            gid=cat_id,
            name=cat.get("name") or cat_id,
            description=cat.get("description") or "",
            image_links=_image_links(
                cat.get("button_image_url") or cat.get("buttonImageUrl"),
                cat.get("header_image_url") or cat.get("headerImageUrl"),
            ),
            is_group_modifier=False,
            is_deleted=_bool(cat.get("is_hidden") or cat.get("isHidden")),
            order=order_idx,
        )

        for item_raw in cat.get("items") or []:
            item = _as_dict(item_raw) or {}
            item_id = _str_or_none(item.get("item_id") or item.get("itemId"))
            if not item_id or item_id in product_ids:
                continue
            product_ids.add(item_id)

            sizes_raw = item.get("item_sizes") or item.get("itemSizes") or []
            size_prices: List[NPSizePriceModel] = []
            image_links: List[str] = []
            weight = None
            nutr: Dict[str, Optional[float]] = {}
            group_modifiers: List[NPGroupModifierModel] = []
            modifiers_collected = False

            # default size first
            sizes_sorted = sorted(
                [_as_dict(s) or {} for s in sizes_raw],
                key=lambda s: (0 if _bool(s.get("is_default") or s.get("isDefault")) else 1),
            )

            for size in sizes_sorted:
                if _bool(size.get("is_hidden") or size.get("isHidden")):
                    continue
                size_id = _str_or_none(size.get("size_id") or size.get("sizeId"))
                size_name = size.get("size_name") or size.get("sizeName") or "Стандарт"
                price = _pick_price(size.get("prices"), organization_id)
                is_default = _bool(size.get("is_default") or size.get("isDefault"))

                if size_id and size_id not in sizes_by_id:
                    sizes_by_id[size_id] = NSizeModel(
                        id=size_id,
                        name=str(size_name),
                        priority=1 if is_default else 2,
                        isDefault=is_default,
                    )

                size_prices.append(
                    NPSizePriceModel(
                        sizeId=size_id,
                        price=NPSPPriceModel(
                            currentPrice=price,
                            isIncludedInMenu=True,
                            nextPrice=None,
                            nextIncludedInMenu=False,
                            nextDatePrice=None,
                        ),
                    )
                )
                image_links.extend(
                    _image_links(
                        size.get("button_image_url") or size.get("buttonImageUrl"),
                        size.get("button_image_cropped_url")
                        or size.get("buttonImageCroppedUrl"),
                    )
                )
                if weight is None:
                    weight = _float_or_none(
                        size.get("portion_weight_grams") or size.get("portionWeightGrams")
                    )
                if not nutr:
                    nutr = _nutrition_map(size)

                if not modifiers_collected:
                    for mg_raw in size.get("item_modifier_groups") or size.get(
                        "itemModifierGroups"
                    ) or []:
                        mg = _as_dict(mg_raw) or {}
                        if _bool(mg.get("is_hidden") or mg.get("isHidden")):
                            continue
                        mg_id = _str_or_none(
                            mg.get("item_group_id") or mg.get("itemGroupId")
                        )
                        if not mg_id:
                            continue
                        restr = _first_restriction(mg.get("restrictions"))
                        min_amount = _int_or(
                            restr.get("min_quantity", restr.get("minQuantity")), 0
                        )
                        max_amount = _int_or(
                            restr.get("max_quantity", restr.get("maxQuantity")), 0
                        )
                        default_amount = _int_or(
                            restr.get("by_default", restr.get("byDefault")), 0
                        )
                        add_group(
                            gid=mg_id,
                            name=mg.get("name") or mg_id,
                            description=mg.get("description") or "",
                            is_group_modifier=True,
                            code=_str_or_none(mg.get("sku")),
                        )
                        child_mods: List[NPModifierModel] = []
                        for child_raw in mg.get("items") or []:
                            child = _as_dict(child_raw) or {}
                            if _bool(child.get("is_hidden") or child.get("isHidden")):
                                continue
                            add_modifier_product(child)
                            child_id = _str_or_none(
                                child.get("item_id") or child.get("itemId")
                            )
                            if not child_id:
                                continue
                            crestr = _first_restriction(child.get("restrictions"))
                            child_mods.append(
                                NPModifierModel(
                                    id=child_id,
                                    defaultAmount=_int_or(
                                        crestr.get("by_default", crestr.get("byDefault")),
                                        0,
                                    ),
                                    minAmount=_int_or(
                                        crestr.get("min_quantity", crestr.get("minQuantity")),
                                        0,
                                    ),
                                    maxAmount=_int_or(
                                        crestr.get("max_quantity", crestr.get("maxQuantity")),
                                        0,
                                    ),
                                    required=_int_or(
                                        crestr.get("min_quantity", crestr.get("minQuantity")),
                                        0,
                                    )
                                    > 0,
                                    hideIfDefaultAmount=_bool(
                                        crestr.get(
                                            "hide_if_default_quantity",
                                            crestr.get("hideIfDefaultQuantity"),
                                        )
                                    ),
                                    splittable=None,
                                    freeOfChargeAmount=_int_or(
                                        crestr.get(
                                            "free_quantity", crestr.get("freeQuantity")
                                        ),
                                        0,
                                    ),
                                )
                            )
                        group_modifiers.append(
                            NPGroupModifierModel(
                                id=mg_id,
                                minAmount=min_amount,
                                maxAmount=max_amount,
                                required=min_amount > 0,
                                childModifiersHaveMinMaxRestrictions=_bool(
                                    mg.get("child_modifiers_have_min_max_restrictions")
                                    or mg.get("childModifiersHaveMinMaxRestrictions")
                                ),
                                childModifiers=child_mods,
                                hideIfDefaultAmount=_bool(
                                    restr.get(
                                        "hide_if_default_quantity",
                                        restr.get("hideIfDefaultQuantity"),
                                    )
                                ),
                                defaultAmount=default_amount,
                                splittable=_bool(
                                    mg.get("can_be_divided") or mg.get("canBeDivided")
                                ),
                                freeOfChargeAmount=_int_or(
                                    restr.get("free_quantity", restr.get("freeQuantity")),
                                    0,
                                ),
                            )
                        )
                    modifiers_collected = True

            if not size_prices:
                size_prices = [
                    NPSizePriceModel(
                        sizeId=None,
                        price=NPSPPriceModel(
                            currentPrice=0.0,
                            isIncludedInMenu=True,
                            nextPrice=None,
                            nextIncludedInMenu=False,
                            nextDatePrice=None,
                        ),
                    )
                ]

            ptype = item.get("type") or "Dish"
            products.append(
                NProductModel(
                    id=item_id,
                    code=_str_or_none(item.get("sku")),
                    name=item.get("name") or item_id,
                    description=item.get("description") or "",
                    type=ptype,
                    orderItemType=item.get("order_item_type")
                    or item.get("orderItemType")
                    or "Product",
                    measureUnit=item.get("measure_unit")
                    or item.get("measureUnit")
                    or "порц",
                    splittable=_bool(
                        item.get("can_be_divided") or item.get("canBeDivided")
                    ),
                    sizePrices=size_prices,
                    modifiers=[],
                    groupModifiers=group_modifiers,
                    imageLinks=_image_links(*image_links),
                    doNotPrintInCheque=False,
                    parentGroup=cat_id,
                    order=0,
                    fullNameEnglish=None,
                    useBalanceForSell=_bool(
                        item.get("use_balance_for_sell")
                        or item.get("useBalanceForSell")
                    ),
                    canSetOpenPrice=_bool(
                        item.get("can_set_open_price") or item.get("canSetOpenPrice")
                    ),
                    groupId=cat_id,
                    productCategoryId=_str_or_none(
                        item.get("product_category_id") or item.get("productCategoryId")
                    ),
                    weight=weight,
                    fatAmount=nutr.get("fats"),
                    proteinsAmount=nutr.get("proteins"),
                    energyAmount=nutr.get("energy"),
                    carbohydratesAmount=nutr.get("carbs"),
                    fatFullAmount=None,
                    proteinsFullAmount=None,
                    carbohydratesFullAmount=None,
                    energyFullAmount=None,
                    isDeleted=_bool(item.get("is_hidden") or item.get("isHidden")),
                    tags=_tag_names(item.get("tags")),
                    additionalInfo=None,
                    seoDescription=None,
                    seoText=None,
                    seoKeywords=None,
                    seoTitle=None,
                    modifierSchemaId=_str_or_none(
                        item.get("modifier_schema_id") or item.get("modifierSchemaId")
                    ),
                    modifierSchemaName=item.get("modifier_schema_name")
                    or item.get("modifierSchemaName"),
                )
            )

    revision = root.get("revision")
    try:
        revision_int = int(revision) if revision is not None else 0
    except (TypeError, ValueError):
        revision_int = 0

    return BaseNomenclatureModel(
        groups=groups,
        productCategories=product_categories,
        products=products,
        sizes=list(sizes_by_id.values()),
        revision=revision_int,
    )
