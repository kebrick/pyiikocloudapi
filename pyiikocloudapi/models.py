from decimal import Decimal
from enum import Enum
from typing import Optional, List, Union, Any, Dict, Iterable

from pydantic import BaseModel, Field, field_validator


class IdNameModel(BaseModel):
    id: str
    name: str

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)

    def __str__(self):
        return self.name


class BaseResponseModel(BaseModel):
    correlation_id: Optional[str] = Field(None, alias='correlationId')


class ErrorModel(BaseResponseModel):
    error_description: Optional[str] = Field(None, alias='errorDescription')
    error: Optional[str] = None


class CustomErrorModel(ErrorModel):
    status_code: Optional[str] = None


class ExternalDataModel(BaseModel):
    key: str
    value: str


class OrganizationModel(IdNameModel):
    class ResponseTypeEnum(str, Enum):
        simple = "Simple"
        extended = "Extended"

    class OAddressFormatTypeEnum(str, Enum):
        legacy = "Legacy"
        city = "City"
        international = "International"
        int_no_postcode = "IntNoPostcode"

    class DeliveryOrderPaymentSettingsEnum(str, Enum):
        when_order_on_the_way = "WhenOrderOnTheWay"
        when_order_closed = "WhenOrderClosed"

    class AddressLookupEnum(str, Enum):
        da_data = "DaData"
        get_address = "GetAddress"
        ya = "Ya"
        google_places = "GooglePlaces"

    country: Optional[str] = None
    restaurant_address: Optional[str] = Field(None, alias="restaurantAddress")
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    use_uae_addressing_system: Optional[bool] = Field(None, alias="useUaeAddressingSystem")
    version: Optional[str] = None
    currency_iso_name: Optional[str] = Field(None, alias="currencyIsoName")
    currency_minimum_denomination: Optional[Decimal] = Field(None, alias="currencyMinimumDenomination")
    country_phone_code: Optional[str] = Field(None, alias="countryPhoneCode")
    marketing_source_required_in_delivery: Optional[bool] = Field(None, alias="marketingSourceRequiredInDelivery")
    default_delivery_city_id: Optional[str] = Field(None, alias="defaultDeliveryCityId")
    delivery_city_ids: Optional[List[str]] = Field(None, alias="deliveryCityIds")
    delivery_service_type: Optional[str] = Field(None, alias="deliveryServiceType")
    delivery_order_payment_settings: Optional[DeliveryOrderPaymentSettingsEnum] = Field(None, alias="deliveryOrderPaymentSettings")
    default_call_center_payment_type_id: Optional[str] = Field(None, alias="defaultCallCenterPaymentTypeId")
    order_item_comment_enabled: Optional[bool] = Field(None, alias="orderItemCommentEnabled")
    inn: Optional[str] = None
    addressFormatType: Optional[OAddressFormatTypeEnum] = Field(None, alias="addressFormatType")
    is_confirmation_enabled: Optional[bool] = Field(None, alias="isConfirmationEnabled")
    confirm_allowed_interval_in_minutes: Optional[int] = Field(None, alias="confirmAllowedIntervalInMinutes")
    is_cloud: Optional[bool] = Field(None, alias="isCloud")
    is_anonymous_guests_allowed: Optional[bool] = Field(None, alias="isAnonymousGuestsAllowed")
    address_lookup: Optional[List[AddressLookupEnum]] = Field(None, alias="addressLookup")
    response_type: ResponseTypeEnum = Field(alias="responseType")
    code: Optional[str] = None
    external_data: Optional[List[ExternalDataModel]] = Field(None, alias="externalData")

    def __str__(self):
        return self.name


class OrganizationExtendedModel(IdNameModel):
    class ResponseTypeEnum(str, Enum):
        simple = "Simple"
        extended = "Extended"

    class OAddressFormatTypeEnum(str, Enum):
        legacy = "Legacy"
        city = "City"
        international = "International"
        int_no_postcode = "IntNoPostcode"

    country: Optional[str] = None
    restaurant_address: Optional[str] = Field(None, alias="restaurantAddress")
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    use_uae_addressing_system: Optional[bool] = Field(None, alias="useUaeAddressingSystem")
    version: Optional[str] = None
    currency_iso_name: Optional[str] = Field(None, alias="currencyIsoName")
    currency_minimum_denomination: Optional[Decimal] = Field(None, alias="currencyMinimumDenomination")
    country_phone_code: Optional[str] = Field(None, alias="countryPhoneCode")
    marketing_source_required_in_delivery: Optional[bool] = Field(None, alias="marketingSourceRequiredInDelivery")
    default_delivery_city_id: Optional[str] = Field(None, alias="defaultDeliveryCityId")
    delivery_city_ids: Optional[List[str]] = Field(None, alias="deliveryCityIds")
    delivery_service_type: Optional[str] = Field(None, alias="deliveryServiceType")
    default_call_center_payment_type_id: Optional[str] = Field(None, alias="defaultCallCenterPaymentTypeId")
    order_item_comment_enabled: Optional[bool] = Field(None, alias="orderItemCommentEnabled")
    inn: Optional[str] = None
    addressFormatType: Optional[OAddressFormatTypeEnum] = Field(None, alias="addressFormatType")
    is_confirmation_enabled: Optional[bool] = Field(None, alias="isConfirmationEnabled")
    confirm_allowed_interval_in_minutes: Optional[int] = Field(None, alias="confirmAllowedIntervalInMinutes")
    response_type: ResponseTypeEnum = Field(alias="responseType")

    def __str__(self):
        return self.name


class BaseOrganizationsModel(BaseResponseModel):
    organizations: List[OrganizationModel]

    def __list_id__(self):
        return [org.id for org in self.organizations]


class EmployeeItemModel(BaseModel):
    id: str
    first_name: Optional[str] = Field(None, alias='firstName')
    middle_name: Optional[str] = Field(None, alias='middleName')
    last_name: Optional[str] = Field(None, alias='lastName')
    display_name: str = Field(alias='displayName')
    code: str
    is_deleted: bool = Field(alias='isDeleted')


class EmployeesModel(BaseModel):
    organization_id: str = Field(alias='organizationId')
    items: Optional[List[EmployeeItemModel]] = None

class EmployeeTerminalModel(BaseModel):
    terminal_group_ids: List[str] = Field(alias='terminalGroupIds')

class EmployeeIsOpenModel(ErrorModel):
   is_session_Opened: Optional[bool] = Field(None, alias='isSessionOpened')

class CouriersModel(BaseResponseModel):
    employees: List[EmployeesModel]

    def get_by_employee_code(self, employee_code: str):
        return next(x for i in self.employees for x in i.items if x.code == employee_code)

    def get_by_employee_id(self, employee_id: str):
        return next(x for i in self.employees for x in i.items if x.id == employee_id)


class CustomerModel(BaseModel):
    id: str
    name: str
    surname: Optional[str] = None
    comment: Optional[str] = None
    gender: str
    in_blacklist: bool = Field(False, alias="inBlacklist")
    blacklist_reason: Optional[str] = Field(None, alias="blacklistReason")
    birthdate: Optional[str] = None
    type: str = Field("regular", alias="type")


class CauseModel(BaseModel):
    id: str
    name: str


class CancelInfoModel(BaseModel):
    whenCancelled: str
    cause: CauseModel
    comment: Optional[str] = None


class EmployeeModel(BaseModel):
    id: str
    name: str
    phone: Optional[str] = None


class CourierInfoModel(BaseModel):
    courier: EmployeeModel
    is_courier_selected_manually: bool = Field(alias="isCourierSelectedManually")


class ProblemOrderModel(BaseModel):
    has_problem: bool = Field(alias="hasProblem")
    description: Optional[str] = None


class MarketingSourceOrderModel(BaseModel):
    id: str
    name: str


class ExternalCourierServiceOrderModel(BaseModel):
    id: str
    name: str


class ConceptionOrderModel(BaseModel):
    id: str
    name: str
    code: str


class GuestsInfoOrderModel(BaseModel):
    count: int
    split_between_persons: bool = Field(alias="splitBetweenPersons")


class CombosItemOrderModel(BaseModel):
    id: str
    name: str
    amount: int
    price: float
    source_id: str = Field(alias="sourceId")


class PIOPaymentTypeModel(BaseModel):
    id: str
    name: str
    kind: str


class PaymentItemOrderModel(BaseModel):
    payment_type: PIOPaymentTypeModel = Field(alias="paymentType")
    sum: float
    is_preliminary: bool = Field(alias="isPreliminary")
    is_external: bool = Field(alias="isExternal")
    is_processed_externally: bool = Field(alias="isProcessedExternally")
    is_fiscalized_externally: Optional[bool] = Field(None, alias="isFiscalizedExternally")


class TipsTypeModel(BaseModel):
    id: str
    name: str


class TipsItemOrderModel(BaseModel):
    tips_type: TipsTypeModel = Field(alias="tipsType")
    payment_type: PIOPaymentTypeModel = Field(alias="paymentType")
    sum: float
    is_preliminary: bool = Field(alias="isPreliminary")
    is_external: bool = Field(alias="isExternal")
    is_processed_externally: bool = Field(alias="isProcessedExternally")
    is_fiscalized_externally: Optional[bool] = Field(None, alias="isFiscalizedExternally")


class DiscountTypeModel(BaseModel):
    id: str
    name: str


class OrderItemComboInformationModel(BaseModel):
    combo_id: str = Field(alias="comboId")
    combo_source_id: str = Field(alias="comboSourceId")
    group_id: str = Field(alias="groupId")


class DiscountsItemOrderModel(BaseModel):
    discount_type: DiscountTypeModel = Field(alias="discountType")
    sum: float
    selective_positions: Optional[List[str]] = Field(None, alias="selectivePositions")


class OrderItemDeletionMethodModel(BaseModel):
    id: str
    comment: Optional[str] = None
    removal_type: Optional[IdNameModel] = Field(None, alias="removalType")


class OrderItemDeletedModel(BaseModel):
    deletion_method: Optional[OrderItemDeletionMethodModel] = Field(None, alias="deletionMethod")


class CDOrderTypeModel(BaseModel):
    id: str
    name: str
    order_service_type: str = Field(alias="orderServiceType")


class MOrderProductItemModel(BaseModel):
    product: IdNameModel = Field(alias="product")
    amount: float
    amount_independent_of_parent_amount: bool = Field(alias="amountIndependentOfParentAmount")
    product_group: IdNameModel = Field(alias="productGroup")
    price: float
    price_predefined: bool = Field(alias="pricePredefined")
    result_sum: Optional[float] = None
    deleted: Optional[OrderItemDeletedModel] = Field(None, alias="deleted")
    position_id: Optional[str] = Field(None, alias="positionId")
    default_amount: Optional[int] = Field(None, alias="defaultAmount")
    hide_if_default_amount: Optional[bool] = Field(None, alias="hideIfDefaultAmount")
    tax_percent: Optional[float] = Field(None, alias="taxPercent")


class OrderProductItemModel(BaseModel):
    product: IdNameModel = Field(alias="product")
    modifiers: Optional[List[MOrderProductItemModel]] = None
    price: Optional[float] = None
    cost: float
    price_predefined: bool = Field(alias="pricePredefined")
    position_id: Optional[str] = Field(None, alias="positionId")
    tax_percent: Optional[float] = Field(None, alias="taxPercent")
    type: str
    status: str
    deleted: Optional[OrderItemDeletedModel] = None
    amount: float
    comment: Optional[str] = None
    when_printed: Optional[str] = Field(None, alias="whenPrinted")
    size: Optional[IdNameModel] = None
    combo_information: Optional[OrderItemComboInformationModel] = Field(None, alias="comboInformation")


class CreatedDeliveryOrderModel(BaseModel):
    parent_delivery_id: Optional[str] = Field(None, alias="parentDeliveryId")
    customer: Optional[CustomerModel] = Field(None, alias="customer")
    phone: str
    # TODO(Kebrick): дописать модель DeliveryPointModel для ключа delivery_point
    delivery_point: Optional[dict] = Field(None, alias="deliveryPoint")
    status: str
    cancel_info: Optional[CancelInfoModel] = Field(None, alias="cancelInfo")
    courier_info: Optional[CourierInfoModel] = Field(None, alias="courierInfo")
    complete_before: str = Field(alias="completeBefore")
    when_created: str = Field(alias="whenCreated")
    when_confirmed: Optional[str] = Field(None, alias="whenConfirmed")
    when_printed: Optional[str] = Field(None, alias="whenPrinted")
    when_sended: Optional[str] = Field(None, alias="whenSended")
    when_delivered: Optional[str] = Field(None, alias="whenDelivered")
    comment: Optional[str] = None
    problem: Optional[ProblemOrderModel] = None
    operator: Optional[EmployeeModel] = None
    marketing_source: Optional[MarketingSourceOrderModel] = Field(None, alias="marketingSource")
    delivery_duration: Optional[int] = Field(None, alias="deliveryDuration")
    index_in_courier_route: Optional[int] = Field(None, alias="indexInCourierRoute")
    cooking_start_time: str = Field(alias="cookingStartTime")
    is_deleted: Optional[bool] = Field(None, alias="isDeleted")
    when_received_by_api: Optional[str] = Field(None, alias="whenReceivedByApi")
    when_received_from_front: Optional[str] = Field(None, alias="whenReceivedFromFront")
    moved_from_delivery_id: Optional[str] = Field(None, alias="movedFromDeliveryId")
    moved_from_terminal_group_id: Optional[str] = Field(None, alias="movedFromTerminalGroupId")
    moved_from_organization_id: Optional[str] = Field(None, alias="movedFromOrganizationId")
    external_courier_service: Optional[ExternalCourierServiceOrderModel] = Field(None, alias="externalCourierService")
    sum: float
    number: int
    source_key: Optional[str] = Field(None, alias="sourceKey")
    when_bill_printed: Optional[str] = Field(None, alias="whenBillPrinted")
    when_closed: Optional[str] = Field(None, alias="whenClosed")
    conception: Optional[ConceptionOrderModel] = None
    guests_info: GuestsInfoOrderModel = Field(alias="guestsInfo")
    items: List[OrderProductItemModel]
    combos: Optional[List[CombosItemOrderModel]] = None
    payments: Optional[List[PaymentItemOrderModel]] = None
    tips: Optional[List[TipsItemOrderModel]] = None
    discounts: Optional[List[DiscountsItemOrderModel]] = None
    order_type: Optional[CDOrderTypeModel] = Field(None, alias="orderType")
    terminal_group_id: str = Field(alias="terminalGroupId")
    processed_payments_sum: Optional[int] = Field(None, alias="processedPaymentsSum")


class ErrorInfoModel(BaseModel):
    # "code": "Common",
    # "message": "string",
    # "description": "string",
    # "additionalData": null
    code: str
    message: Optional[str] = None
    description: Optional[str] = None
    additional_data: Optional[Union[str, list]] = Field(None, alias="additionalData")


class ByOrderItemModel(BaseModel):
    id: str
    external_number: Optional[str] = Field(None, alias='externalNumber')
    organization_id: str = Field(alias='organizationId')
    timestamp: int
    creation_status: Optional[str] = Field(None, alias='creationStatus')
    error_info: Optional[ErrorInfoModel] = Field(None, alias='errorInfo')
    order: Optional[CreatedDeliveryOrderModel] = None

    def get_by_courier_id(self, courier_id: str):
        return self if self.order.courier_info is not None and self.order.courier_info.courier.id == courier_id else None


class ByIdModel(BaseResponseModel):
    orders: Optional[List[ByOrderItemModel]] = None


class OrdersByOrganizationsModel(BaseModel):
    organization_id: str = Field(alias='organizationId')
    orders: Optional[List[ByOrderItemModel]] = None

    def get_by_courier_name(self, courier_name: str):
        return next(i for i in self.orders if
                    i.order.courier_info is not None and str(i.order.courier_info.courier.name) == courier_name)

    def get_by_courier_id(self, courier_id: str):
        return next(i for i in self.orders if
                    i.order.courier_info is not None and i.order.courier_info.courier.id == courier_id)

    # def get_by_courier_id_v2(self, courier_id: str):
    #     for i in self.orders:
    #         out = i.get_by_courier_id(courier_id)
    #         if out is not None:
    #             return out


class ByDeliveryDateAndStatusModel(BaseResponseModel):
    max_revision: int = Field(alias="maxRevision")
    orders_by_organizations: Optional[List[OrdersByOrganizationsModel]] = Field(None, alias="ordersByOrganizations")


class ByDeliveryDateAndSourceKeyAndFilter(ByDeliveryDateAndStatusModel):
    pass


class RegionsItemModel(BaseModel):
    id: str
    name: str
    external_revision: Optional[int] = Field(None, alias="externalRevision")
    is_deleted: bool = Field(alias='isDeleted')


class RegionsModel(BaseModel):
    organization_id: str = Field(alias='organizationId')
    items: Optional[List[RegionsItemModel]] = None


class BaseRegionsModel(BaseResponseModel):
    regions: Optional[List[RegionsModel]] = None


class CitiesItemModel(BaseModel):
    id: str
    name: str
    external_revision: Optional[int] = Field(None, alias="externalRevision")
    is_deleted: bool = Field(alias='isDeleted')
    classifier_id: Optional[str] = Field(None, alias="classifierId")
    additional_info: Optional[str] = Field(None, alias="additionalInfo")


class CitiesModel(BaseModel):
    organization_id: str = Field(alias='organizationId')
    items: Optional[List[CitiesItemModel]] = None


class BaseCitiesModel(BaseResponseModel):
    cities: Optional[List[CitiesModel]] = None


class StreetsItemModel(BaseModel):
    id: str
    name: str
    external_revision: Optional[int] = Field(None, alias="externalRevision")
    classifier_id: Optional[str] = Field(None, alias="classifierId")
    is_deleted: bool = Field(alias='isDeleted')


# class StreetsModel(BaseModel):
#     correlation_id: str = Field(alias='correlationId')
#     items: Optional[List[RegionsItemModel]]


class BaseStreetByCityModel(BaseResponseModel):
    streets: Optional[List[StreetsItemModel]] = None


class TerminalGroupItemModel(BaseModel):
    id: str
    name: str
    organization_id: str = Field(alias="organizationId")
    address: Optional[str] = None


class TerminalGroupsModel(BaseModel):
    organization_id: str = Field(alias='organizationId')
    items: Optional[List[TerminalGroupItemModel]] = None


class BaseTerminalGroupsModel(BaseResponseModel):
    terminal_groups: Optional[List[TerminalGroupsModel]] = Field(None, alias="terminalGroups")


class TGIsAliveItemModel(BaseModel):
    isAlive: bool = Field(alias="isAlive")
    terminal_group_id: str = Field(alias="terminalGroupId")
    organization_id: str = Field(alias='organizationId')


class BaseTGIsAliveyModel(BaseResponseModel):
    is_alive_status: Optional[List[TGIsAliveItemModel]] = Field(None, alias="isAliveStatus")


# class COrderCustomerModel(BaseModel):
#     id: Optional[str]
#     name: Optional[str]
#     surname: Optional[str]
#     comment: Optional[str]
#     birthdate: Optional[str]
#     email: Optional[str]
#     should_receive_order_status_notifications: Optional[bool] = Field(alias="shouldReceiveOrderStatusNotifications")
#     gender: Optional[str]
#
#
# class COrderGuestsModel(BaseModel):
#     count: int
#
#
# class COrderComboModel(BaseModel):
#     id: str
#     name: str
#     amount: float
#     price: float
#     source_id: str = Field(alias="sourceId")
#     program_id: Optional[str] = Field(alias="programId")
#
#
# class COrderPaymentAdditionalDataModel(BaseModel):
#     credential: str
#     search_scope: str = Field(alias="searchScope", )
#     type: str
#
#
# class COrderPaymentModel(BaseModel):
#     payment_type_kind: str = Field(alias="paymentTypeKind")
#     sum: float
#     payment_type_id: str = Field(alias="paymentTypeId")
#     is_processed_externally: Optional[bool] = Field(alias="isProcessedExternally")
#     payment_additional_data: Optional[COrderPaymentAdditionalDataModel] = Field(alias="paymentAdditionalData")
#     is_fiscalized_externally: Optional[bool] = Field(alias="isFiscalizedExternally")
#
#
# class COrderTipsItemModel(BaseModel):
#     payment_type_kind: str = Field(alias="paymentTypeKind")
#     payment_type_id: str = Field(alias="paymentTypeId")
#     sum: float
#     tips_type_id: Optional[str] = Field(alias="tipsTypeId")
#     is_processed_externally: Optional[bool] = Field(alias="isProcessedExternally")
#     payment_additional_data: Optional[COrderPaymentAdditionalDataModel] = Field(alias="paymentAdditionalData")
#     is_fiscalized_externally: Optional[bool] = Field(alias="isFiscalizedExternally")
#
#
# class COrderCardModel(BaseModel):
#     track: str
#
#
# class COrderDiscountsModel(BaseModel):
#     discount_type_id: str = Field(alias="discountTypeId")
#     sum: Optional[float]
#     selective_positions: Optional[List[str]] = Field(alias="selectivePositions")
#     type: str
#
#
# class COrderDiscountsInfoModel(BaseModel):
#     card: Optional[COrderCardModel]
#     discounts: Optional[List[COrderDiscountsModel]]
#
#
# class COrderIikoCard5InfoModel(BaseModel):
#     coupon: Optional[str]
#     applicable_manual_conditions: Optional[List[str]] = Field(alias="applicableManualConditions")
#
#
# class COrderModel(BaseModel):
#     id: Optional[str]
#     external_number: Optional[str] = Field(alias='externalNumber')
#     table_ids: Optional[List[str]]
#     customer: Optional[CustomerModel]
#     phone: Optional[str]
#     guests: Optional[COrderGuestsModel]
#     tab_name: Optional[str] = Field(alias="tabName")
#     items: List[COrderItemsModel]
#     combos: Optional[List[COrderComboModel]]
#     payments: Optional[List[COrderPaymentModel]]
#     tips: Optional[List[COrderTipsItemModel]]
#     source_key: Optional[str] = Field(alias="sourceKey")
#     discounts_info: Optional[COrderDiscountsInfoModel] = Field(alias="discountsInfo")
#     iiko_card5_info: Optional[COrderIikoCard5InfoModel] = Field(alias="iikoCard5Info")
#     order_type_id: Optional[str] = Field("orderTypeId")
#
#
# class COrderSettings(BaseModel):
#     transport_to_front_timeout: int = Field(alias="transportToFrontTimeout", default=0)
#
#
# class BaseCOrderModel(BaseModel):
#     organization_id: str = Field(alias="organizationId")
#     terminal_group_id: Optional[str] = Field(alias="terminalGroupId")
#     order: COrderModel
#     createOrderSettings: Optional[COrderSettings]


class OrderDetailWaiterModel(IdNameModel):
    phone: Optional[str] = None


class OrderItemCreatedModel(BaseModel):
    product: IdNameModel
    modifiers: Optional[List[dict]] = None
    price: float
    cost: float
    price_predefined: bool = Field(alias="pricePredefined")
    position_id: Optional[str] = Field(None, alias="positionId")
    tax_percent: Optional[float] = Field(None, alias="taxPercent")
    type: str
    status: str
    deleted: Optional[OrderItemDeletedModel] = None
    amount: float
    comment: Optional[str] = None
    when_printed: Optional[str] = None
    size: Optional[IdNameModel] = None
    combo_information: Optional[OrderItemComboInformationModel] = Field(None, alias="comboInformation")


class CreateOrderDetailModel(CreatedDeliveryOrderModel):
    table_ids: Optional[List[str]] = None
    waiter: Optional[OrderDetailWaiterModel] = None
    tab_name: Optional[str] = Field(None, alias="tabName")


class COICreationStatusModel(str, Enum):
    success = "Success"
    in_progress = "InProgress"
    error = "Error"


class CreatedOrderInfoModel(BaseModel):
    id: str
    external_number: Optional[str] = Field(None, alias='externalNumber')
    organization_id: str = Field(alias='organizationId')
    timestamp: int
    creation_status: Optional[COICreationStatusModel] = Field(None, alias='creationStatus')
    error_info: Optional[ErrorInfoModel] = Field(None, alias="errorInfo")
    order: CreateOrderDetailModel


class CreateDeliveryOrderInfoModel(CreatedOrderInfoModel):
    order: Optional[CreatedDeliveryOrderModel] = None


class BaseCreatedOrderInfoModel(BaseResponseModel):
    order_info: CreatedOrderInfoModel = Field(alias="orderInfo")


class BaseCreatedDeliveryOrderInfoModel(BaseResponseModel):
    order_info: CreateDeliveryOrderInfoModel = Field(alias="orderInfo")


class NomenclatureGroupModel(BaseModel):
    """
    imageLinks - Links to images.
    parentGroup	- Parent group.
    order - Group's order (priority) in menu.
    isIncludedInMenu - On-the-menu attribute.
    isGroupModifier - Is group modifier attribute.true - group modifier. false - external menu group.
    id - ID.
    code - SKU.
    name - Name.
    description	- Description.
    additionalInfo - Additional information.
    tags - Tags.
    isDeleted - Is-Deleted attribute.
    seoDescription - SEO description for client.
    seoText	- SEO text for robots.
    seoKeywords	- SEO key words.
    seoTitle - SEO header.
    """
    image_links: List[str] = Field(alias="imageLinks")
    parent_group: Optional[str] = Field(None, alias="parentGroup")
    order: int
    is_included_in_menu: bool = Field(alias="isIncludedInMenu")
    is_group_modifier: bool = Field(alias="isGroupModifier")
    id: str
    code: Optional[str] = None
    name: str
    description: Optional[str] = None
    additional_info: Optional[str] = Field(None, alias="additionalInfo")
    tags: Optional[List[str]] = None
    is_deleted: Optional[bool] = Field(None, alias="isDeleted")
    seo_description: Optional[str] = Field(None, alias="seoDescription")
    seo_text: Optional[str] = Field(None, alias="seoText")
    seo_keywords: Optional[str] = Field(None, alias="seoKeywords")
    set_title: Optional[str] = Field(None, alias="seoTitle")

    def __str__(self):
        return self.name


class NProductCategoriesModel(BaseModel):
    id: str
    name: str
    is_deleted: bool = Field(alias="isDeleted")

    def __str__(self):
        return self.name


class NSizeModel(BaseModel):
    id: str
    name: str
    priority: Optional[int] = None
    is_default: Optional[bool] = Field(None, alias="isDefault")

    def __str__(self):
        return self.name


class NPSPPriceModel(BaseModel):
    current_price: float = Field(alias="currentPrice")
    is_included_in_menu: bool = Field(alias="isIncludedInMenu")
    next_price: Optional[float] = Field(None, alias="nextPrice")
    next_included_in_menu: bool = Field(alias="nextIncludedInMenu")
    next_date_price: Optional[str] = Field(None, alias="nextDatePrice")

    def __str__(self):
        return self.current_price


class NPSizePriceModel(BaseModel):
    size_id: Optional[str] = Field(None, alias="sizeId")
    price: NPSPPriceModel


class NPModifierModel(BaseModel):
    id: str
    default_amount: Optional[int] = Field(None, alias="defaultAmount")
    min_amount: int = Field(alias="minAmount")
    max_amount: int = Field(alias="maxAmount")
    required: Optional[bool] = None
    hide_if_default_amount: Optional[bool] = Field(None, alias='hideIfDefaultAmount')
    splittable: Optional[bool] = None
    free_of_charge_amount: Optional[int] = Field(None, alias="freeOfChargeAmount")

    def __str__(self):
        return self.id


class NPGroupModifierModel(BaseModel):
    id: str
    min_amount: int = Field(alias="minAmount")
    max_amount: int = Field(alias="maxAmount")
    required: bool
    child_modifiers_have_min_max_restrictions: Optional[bool] = Field(None,
                                                                      alias='childModifiersHaveMinMaxRestrictions')
    child_modifiers: List[NPModifierModel] = Field(alias='childModifiers')
    hide_if_default_amount: Optional[bool] = Field(None, alias='hideIfDefaultAmount')
    default_amount: Optional[int] = Field(None, alias="defaultAmount")
    splittable: Optional[bool] = None
    free_of_charge_amount: Optional[int] = Field(None, alias="freeOfChargeAmount")

    def __str__(self):
        return self.id


class NProductModel(BaseModel):
    fat_amount: Optional[float] = Field(None, alias="fatAmount")
    proteins_amount: Optional[float] = Field(None, alias="proteinsAmount")
    carbohydrates_amount: Optional[float] = Field(None, alias="energyAmount")
    energy_amount: Optional[float] = Field(None, alias="carbohydratesAmount")
    fat_full_amount: Optional[float] = Field(None, alias="fatFullAmount")
    proteins_full_amount: Optional[float] = Field(None, alias="proteinsFullAmount")
    carbohydrates_full_amount: Optional[float] = Field(None, alias="carbohydratesFullAmount")
    energy_full_amount: Optional[float] = Field(None, alias="energyFullAmount")
    weight: Optional[float] = None
    group_id: Optional[str] = Field(None, alias="groupId")
    product_category_id: Optional[str] = Field(None, alias="productCategoryId")
    type: Optional[str] = None
    order_item_type: str = Field(alias="orderItemType")
    modifier_schema_id: Optional[str] = Field(None, alias="modifierSchemaId")
    modifier_schema_name: Optional[str] = Field(None, alias="modifierSchemaName")
    splittable: bool
    measure_unit: str = Field(alias="measureUnit")
    size_prices: List[NPSizePriceModel] = Field(alias="sizePrices")
    modifiers: List[NPModifierModel]
    group_modifiers: List[Optional[NPGroupModifierModel]] = Field(alias='groupModifiers')
    image_links: List[str] = Field(alias="imageLinks")
    do_not_print_in_cheque: bool = Field(alias='doNotPrintInCheque')
    parent_group: Optional[str] = Field(None, alias='parentGroup')
    order: int
    full_name_english: Optional[str] = Field(None, alias='fullNameEnglish')
    use_balance_for_sell: bool = Field(alias='useBalanceForSell')
    can_set_open_price: bool = Field(alias="canSetOpenPrice")
    id: str
    code: Optional[str] = None
    name: str
    description: Optional[str] = None
    additional_info: Optional[str] = Field(None, alias='additionalInfo')
    tags: Optional[List[str]] = None
    is_deleted: Optional[bool] = Field(None, alias="isDeleted")
    seo_description: Optional[str] = Field(None, alias="seoDescription")
    seo_text: Optional[str] = Field(None, alias="seoText")
    seo_keywords: Optional[str] = Field(None, alias="seoKeywords")
    set_title: Optional[str] = Field(None, alias="seoTitle")

    def __str__(self):
        return self.name


class BaseNomenclatureModel(BaseResponseModel):
    groups: List[NomenclatureGroupModel]
    product_categories: List[NProductCategoriesModel] = Field(alias="productCategories")
    products: List[NProductModel]
    sizes: List[NSizeModel]
    revision: int

    def __str__(self):
        return str(self.revision)


class BaseMenuModel(BaseResponseModel):
    external_menus: Optional[List[IdNameModel]] = Field(None, alias="externalMenus")
    price_categories: Optional[List[IdNameModel]] = Field(None, alias="priceCategories")


class ICIAllergenGroupModel(IdNameModel):
    code: str


class MBIdICTaxCategoryModel(IdNameModel):
    percentage: Optional[float] = None


class MBIdICISPriceModel(BaseModel):
    """Цена во внешнем меню: v2 (organizationId) или v3 (organizations[])."""
    model_config = {"extra": "ignore", "populate_by_name": True}

    organization_id: Optional[str] = Field(None, alias="organizationId")
    organizations: Optional[List[str]] = None
    price: Optional[Union[float, str, int]] = None
    tax_category_id: Optional[str] = Field(None, alias="taxCategoryId")


class MBIdICISIMGRestrictionModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    min_quantity: Optional[int] = Field(0, alias="minQuantity")
    max_quantity: Optional[int] = Field(0, alias="maxQuantity")
    free_quantity: Optional[int] = Field(0, alias="freeQuantity")
    by_default: Optional[Union[int, str]] = Field(0, alias="byDefault")
    hide_if_default_quantity: Optional[bool] = Field(None, alias="hideIfDefaultQuantity")


class MBIdICISIMGItemModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    prices: Optional[List[MBIdICISPriceModel]] = None
    sku: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    button_image: Optional[str] = Field(None, alias="buttonImage")
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")
    restrictions: Optional[Union[MBIdICISIMGRestrictionModel, List[MBIdICISIMGRestrictionModel]]] = None
    allergen_groups: Optional[List[ICIAllergenGroupModel]] = Field(None, alias="allergenGroups")
    nutrition_per_hundred_grams: Optional[Any] = Field(None, alias="nutritionPerHundredGrams")
    nutritions: Optional[Any] = None
    portion_weight_grams: Optional[Union[float, str, int]] = Field(None, alias="portionWeightGrams")
    tags: Optional[List[Any]] = None
    item_id: Optional[str] = Field(None, alias="itemId")
    is_hidden: Optional[bool] = Field(None, alias="isHidden")
    product_category_id: Optional[str] = Field(None, alias="productCategoryId")


class MBIdICISItemModifierGroupModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    items: Optional[List[MBIdICISIMGItemModel]] = None
    name: Optional[str] = None
    description: Optional[str] = None
    restrictions: Optional[MBIdICISIMGRestrictionModel] = None
    can_be_divided: Optional[Union[bool, str]] = Field(None, alias="canBeDivided")
    item_group_id: Optional[str] = Field(None, alias="itemGroupId")
    child_modifiers_have_min_max_restrictions: Optional[bool] = Field(
        None, alias="childModifiersHaveMinMaxRestrictions"
    )
    sku: Optional[str] = None
    is_hidden: Optional[bool] = Field(None, alias="isHidden")


class MBIdICItemSizeModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    prices: Optional[Union[MBIdICISPriceModel, List[MBIdICISPriceModel]]] = None
    item_modifier_groups: Optional[List[MBIdICISItemModifierGroupModel]] = Field(
        None, alias="itemModifierGroups"
    )
    sku: Optional[str] = None
    size_code: Optional[str] = Field(None, alias="sizeCode")
    size_name: Optional[str] = Field(None, alias="sizeName")
    is_default: Optional[bool] = Field(None, alias="isDefault")
    portion_weight_grams: Optional[Union[float, str, int]] = Field(None, alias="portionWeightGrams")
    size_id: Optional[str] = Field(None, alias="sizeId")
    nutrition_per_hundred_grams: Optional[Any] = Field(None, alias="nutritionPerHundredGrams")
    nutritions: Optional[Any] = None
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")
    button_image_cropped_url: Optional[str] = Field(None, alias="buttonImageCroppedUrl")
    is_hidden: Optional[bool] = Field(None, alias="isHidden")
    measure_unit_type: Optional[str] = Field(None, alias="measureUnitType")


class MBIdICItemModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    sku: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    allergen_groups: Optional[List[ICIAllergenGroupModel]] = Field(None, alias="allergenGroups")
    allergens: Optional[List[Any]] = None
    item_id: Optional[str] = Field(None, alias="itemId")
    modifier_schema_id: Optional[str] = Field(None, alias="modifierSchemaId")
    modifier_schema_name: Optional[str] = Field(None, alias="modifierSchemaName")
    tax_category: Optional[Any] = None
    order_item_type: Optional[str] = Field(None, alias="orderItemType")
    item_sizes: Optional[List[MBIdICItemSizeModel]] = Field(None, alias="itemSizes")
    type: Optional[str] = None
    measure_unit: Optional[str] = Field(None, alias="measureUnit")
    product_category_id: Optional[str] = Field(None, alias="productCategoryId")
    is_hidden: Optional[bool] = Field(None, alias="isHidden")
    can_set_open_price: Optional[bool] = Field(None, alias="canSetOpenPrice")
    use_balance_for_sell: Optional[bool] = Field(None, alias="useBalanceForSell")
    tags: Optional[List[Any]] = None

    def __str__(self):
        return self.name or self.item_id or ""


class MBIdItemCategoryModel(IdNameModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    description: Optional[str] = None
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")
    header_image_url: Optional[str] = Field(None, alias="headerImageUrl")
    items: Optional[List[MBIdICItemModel]] = None
    iiko_group_id: Optional[str] = Field(None, alias="iikoGroupId")
    is_hidden: Optional[bool] = Field(None, alias="isHidden")


class MenuProductCategoryModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: str
    name: Optional[str] = None
    is_deleted: Optional[bool] = Field(False, alias="isDeleted")

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)


class BaseMenuByIdModel(BaseModel):
    """Ответ /api/2/menu/by_id (itemCategories)."""
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: Optional[Union[str, int]] = None
    name: Optional[str] = None
    description: Optional[str] = None
    item_categories: Optional[List[MBIdItemCategoryModel]] = Field(None, alias="itemCategories")
    product_categories: Optional[List[MenuProductCategoryModel]] = Field(
        None, alias="productCategories"
    )
    revision: Optional[int] = None
    format_version: Optional[int] = Field(None, alias="formatVersion")
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")


# --- /api/menu/v3/by_id ---
# Schema: products (индекс) + itemsGroups[].items (витрина) + modifiers.


class MenuV3SizePriceModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    size_name: Optional[str] = Field(None, alias="sizeName")
    size_code: Optional[str] = Field(None, alias="sizeCode")
    size_id: Optional[str] = Field(None, alias="sizeId")
    menu_item_size_id: Optional[str] = Field(None, alias="menuItemSizeId")
    is_default: Optional[bool] = Field(None, alias="isDefault")
    price: Optional[float] = None
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")
    weight: Optional[Union[float, int]] = None
    sku: Optional[str] = None
    nutritions: Optional[Any] = None
    measure_unit_type: Optional[str] = Field(None, alias="measureUnitType")


class MenuV3RestrictionModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    min_quantity: Optional[Union[float, int]] = Field(None, alias="minQuantity")
    max_quantity: Optional[Union[float, int]] = Field(None, alias="maxQuantity")
    free_quantity: Optional[Union[float, int]] = Field(None, alias="freeQuantity")
    by_default: Optional[Union[float, int]] = Field(None, alias="byDefault")


class MenuV3ModifierGroupItemRef(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: str

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)


class MenuV3ModifierGroupModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: Optional[str] = None
    name: Optional[str] = None
    sku: Optional[str] = None
    restrictions: Optional[MenuV3RestrictionModel] = None
    items: Optional[List[MenuV3ModifierGroupItemRef]] = None


class MenuV3GroupItemModel(BaseModel):
    """Позиция витрины в itemsGroups[].items."""
    model_config = {"extra": "ignore", "populate_by_name": True}

    product_id: str = Field(alias="productId")
    name: Optional[str] = None
    description: Optional[str] = None
    menu_item_id: Optional[str] = Field(None, alias="menuItemId")
    size_prices: Optional[List[MenuV3SizePriceModel]] = Field(None, alias="sizePrices")
    modifier_groups: Optional[List[MenuV3ModifierGroupModel]] = Field(
        None, alias="modifierGroups"
    )

    @field_validator("product_id", mode="before")
    @classmethod
    def _pid_to_str(cls, value: Any) -> str:
        return str(value)


class MenuV3ItemsGroupModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: str
    name: Optional[str] = None
    items: Optional[List[MenuV3GroupItemModel]] = None

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)


class MenuV3ProductIndexModel(BaseModel):
    """Элемент массива products — справочник без name/price."""
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: str
    sku: Optional[str] = None
    measure_unit: Optional[str] = Field(None, alias="measureUnit")
    product_category_id: Optional[str] = Field(None, alias="productCategoryId")
    payment_subject_code: Optional[str] = Field(None, alias="paymentSubjectCode")
    order_item_type: Optional[str] = Field(None, alias="orderItemType")

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)


class MenuV3ModifierModel(BaseModel):
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: str
    name: Optional[str] = None
    description: Optional[str] = None
    sku: Optional[str] = None
    is_hidden: Optional[bool] = Field(None, alias="isHidden")
    button_image_url: Optional[str] = Field(None, alias="buttonImageUrl")
    weight: Optional[Union[float, int]] = None
    measure_unit_type: Optional[str] = Field(None, alias="measureUnitType")
    tags: Optional[List[Any]] = None
    size_prices: Optional[List[MenuV3SizePriceModel]] = Field(None, alias="sizePrices")
    nutritions: Optional[Any] = None
    product_category_id: Optional[str] = Field(None, alias="productCategoryId")
    payment_subject_code: Optional[str] = Field(None, alias="paymentSubjectCode")
    restrictions: Optional[Any] = None

    @field_validator("id", mode="before")
    @classmethod
    def _id_to_str(cls, value: Any) -> str:
        return str(value)


class MenuV3EnrichedItem(BaseModel):
    """Удобное объединение itemsGroups.item + products[id]."""
    model_config = {"extra": "ignore"}

    product_id: str
    menu_item_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    group_id: str
    group_name: Optional[str] = None
    sku: Optional[str] = None
    measure_unit: Optional[str] = None
    product_category_id: Optional[str] = None
    order_item_type: Optional[str] = None
    size_prices: List[MenuV3SizePriceModel] = []
    modifier_groups: List[MenuV3ModifierGroupModel] = []
    default_price: Optional[float] = None
    default_image_url: Optional[str] = None
    weight: Optional[float] = None


class BaseMenuByIdV3Model(BaseModel):
    """Ответ POST /api/menu/v3/by_id."""
    model_config = {"extra": "ignore", "populate_by_name": True}

    id: Optional[Union[str, int]] = None
    name: Optional[str] = None
    products: Optional[List[MenuV3ProductIndexModel]] = None
    items_groups: Optional[List[MenuV3ItemsGroupModel]] = Field(None, alias="itemsGroups")
    modifiers: Optional[List[MenuV3ModifierModel]] = None
    product_categories: Optional[List[MenuProductCategoryModel]] = Field(
        None, alias="productCategories"
    )
    allergen_groups: Optional[List[Any]] = Field(None, alias="allergenGroups")
    override_tax_categories: Optional[Any] = Field(None, alias="overrideTaxCategories")

    def products_by_id(self) -> Dict[str, MenuV3ProductIndexModel]:
        return {p.id: p for p in (self.products or []) if p.id}

    def modifiers_by_id(self) -> Dict[str, MenuV3ModifierModel]:
        return {m.id: m for m in (self.modifiers or []) if m.id}

    def iter_enriched_items(self) -> Iterable[MenuV3EnrichedItem]:
        """Позиции меню с полями из products[] (sku, measureUnit, category)."""
        index = self.products_by_id()
        for group in self.items_groups or []:
            for item in group.items or []:
                meta = index.get(item.product_id)
                sizes = list(item.size_prices or [])
                default = next((s for s in sizes if s.is_default), None) or (
                    sizes[0] if sizes else None
                )
                yield MenuV3EnrichedItem(
                    product_id=item.product_id,
                    menu_item_id=item.menu_item_id,
                    name=item.name or (meta.sku if meta else None) or item.product_id,
                    description=item.description,
                    group_id=group.id,
                    group_name=group.name,
                    sku=(default.sku if default and default.sku else None)
                    or (meta.sku if meta else None),
                    measure_unit=meta.measure_unit if meta else None,
                    product_category_id=(
                        meta.product_category_id if meta else None
                    ),
                    order_item_type=meta.order_item_type if meta else None,
                    size_prices=sizes,
                    modifier_groups=list(item.modifier_groups or []),
                    default_price=default.price if default else None,
                    default_image_url=default.button_image_url if default else None,
                    weight=float(default.weight) if default and default.weight is not None else None,
                )

    def counts(self) -> Dict[str, int]:
        items = sum(len(g.items or []) for g in (self.items_groups or []))
        return {
            "products": len(self.products or []),
            "items_groups": len(self.items_groups or []),
            "items": items,
            "modifiers": len(self.modifiers or []),
            "product_categories": len(self.product_categories or []),
        }


# Cancel Causes
class CCItemModel(IdNameModel):
    is_deleted: bool = Field(alias='isDeleted')


class BaseCancelCausesModel(BaseResponseModel):
    cancel_causes: List[CCItemModel] = Field(alias='cancelCauses')


# OrderTypes
class ORTItemModel(IdNameModel):
    order_service_type: str = Field(alias='orderServiceType')
    is_deleted: bool = Field(alias='isDeleted')
    external_revision: Optional[int] = Field(None, alias="externalRevision")


class OrderTypeModel(BaseModel):
    organization_id: str = Field(alias="organizationId")
    items: List[ORTItemModel]


class BaseOrderTypesModel(BaseResponseModel):
    order_types: List[OrderTypeModel] = Field(alias='orderTypes')


# Discounts
class DIProductCategoryDiscountsModel(BaseModel):
    category_id: str = Field(alias="categoryId")
    category_name: Optional[str] = Field(None, alias='categoryName')
    percent: float


class DItemModel(IdNameModel):
    percent: float
    is_categorised_discount: bool = Field(alias='isCategorisedDiscount')
    product_category_discounts: List[DIProductCategoryDiscountsModel] = Field(alias='productCategoryDiscounts')
    comment: Optional[str] = None
    can_be_applied_selectively: str = Field(alias='canBeAppliedSelectively')
    min_order_sum: Optional[float] = Field(None, aliad='minOrderSum')
    mode: str
    sum: float
    can_apply_by_card_number: bool = Field(alias='canApplyByCardNumber')
    is_manual: bool = Field(alias='isManual')
    is_card: bool = Field(alias='isCard')
    is_automatic: bool = Field(alias='isAutomatic')
    is_deleted: bool = Field(alias='isDeleted')


class DiscountModel(BaseModel):
    organization_id: str
    items: List[DItemModel]


class BaseDiscountsModel(BaseResponseModel):
    discounts: List[DiscountModel]


class CouponInfo(BaseModel):
    id: str
    number: Optional[str] = None
    seriesName: Optional[str] = None
    seriesId: Optional[str] = None
    whenActivated: Optional[str] = None
    isDeleted: Optional[str] = None


class SeriesWithNotActivatedCoupon(BaseModel):
    coupons: List[CouponInfo] = Field(alias="seriesWithNotActivatedCoupons")


class BaseCouponInfo(BaseModel):
    coupons: List[CouponInfo] = Field(alias="couponInfo")


# Payment Types
class PaymentTypeModel(IdNameModel):
    code: Optional[str] = None
    comment: Optional[str] = None
    combinable: bool
    external_revision: Optional[int] = Field(None, alias="externalRevision")
    applicable_marketing_campaigns: List[str] = Field(alias="applicableMarketingCampaigns")
    is_deleted: bool = Field(alias='isDeleted')
    print_cheque: bool = Field(alias='printCheque')
    payment_processing_type: Optional[str] = Field(None, alias='paymentProcessingType')
    payment_type_kind: Optional[str] = Field(None, alias='paymentTypeKind')
    terminal_groups: List[TerminalGroupItemModel] = Field(alias='terminalGroups')


class BasePaymentTypesModel(BaseResponseModel):
    payment_types: List[PaymentTypeModel] = Field(alias='paymentTypes')

    def __list_id__(self):
        return [pt.id for pt in self.payment_types]


# Removal Types
class RemovalTypeModel(IdNameModel):
    comment: Optional[str] = None
    can_writeoff_to_cafe: bool = Field(alias="canWriteoffToCafe")
    can_writeoff_to_waiter: bool = Field(alias="canWriteoffToWaiter")
    can_writeoff_to_user: bool = Field(alias="canWriteoffToUser")
    reason_required: bool = Field(alias="reasonRequired")
    manual: bool
    is_deleted: bool = Field(alias='isDeleted')


class BaseRemovalTypesModel(BaseResponseModel):
    removal_types: RemovalTypeModel = Field(alias="removalTypes")


class Location(BaseModel):
    latitude: int
    longitude: int


class AllowedItem(BaseModel):
    terminal_group_id: str = Field(None, alias="terminalGroupId")
    organization_id: str = Field(None, alias="organizationId")
    delivery_duration_in_minutes: int = Field(None, alias="deliveryDurationInMinutes")
    zone: Optional[str] = None
    delivery_service_product_id: Optional[str] = Field(None, alias="deliveryServiceProductId")


class RejectItemData(BaseModel):
    date_from: Optional[str] = Field(None, alias="dateFrom")
    date_to: Optional[str] = Field(None, alias="dateTo")
    allowed_week_days: Optional[List[str]] = Field(None, alias="allowedWeekDays")
    min_sum: Optional[int] = Field(None, alias="minSum")


class RejectedItem(BaseModel):
    terminal_group_id: Optional[str] = Field(None, alias="terminalGroupId")
    organization_id: Optional[str] = Field(None, alias="organizationId")
    zone: Optional[str] = None
    reject_code: str = Field(alias="rejectCode")
    reject_hint: str = Field(alias="rejectHint")
    reject_item_data: Optional[RejectItemData] = Field(None, alias="rejectItemData")


class DeliveryRestrictionsAllowedModel(BaseModel):
    correlation_id: str = Field(alias="correlationId")
    is_allowed: bool = Field(alias="isAllowed")
    reject_cause: Optional[str] = Field(None, alias="rejectCause")
    address_external_id: Optional[str] = Field(None, alias="addressExternalId")
    location: Optional[Location] = None
    allowed_items: Optional[List[AllowedItem]] = Field(None, alias="allowedItems")
    rejected_items: Optional[List[RejectedItem]] = Field(None, alias="rejectedItems")


# Получите подсказки для группы api-logins rms.
class TipTypeModel(IdNameModel):
    organization_ids: List[str] = Field(alias="organizationIds")
    order_service_types: List[str] = Field(alias="orderServiceTypes")
    payment_types_ids: List[str] = Field(alias="paymentTypesIds")


class BaseTipsTypesModel(BaseResponseModel):
    tips_types: List[TipTypeModel] = Field(alias="tipsTypes")


class BaseStatusExceptModel(BaseModel):
    message: Optional[str] = None


class BaseStatusModel(BaseModel):
    state: COICreationStatusModel
    exception: Optional[BaseStatusExceptModel] = None


class CSGProductModel(BaseModel):
    product_id: str = Field(alias="productId")
    size_id: Optional[str] = Field(None, alias="sizeId")
    forbidden_modifiers: str = Field(alias="forbiddenModifiers")
    price_modification_amount: float = Field(alias="priceModificationAmount")


class CSGroupModel(IdNameModel):
    is_main_group: bool = Field(alias="isMainGroup")
    products: List[CSGProductModel]


class ComboSpecificationModel(BaseModel):
    source_action_id: str = Field(alias="sourceActionId")
    category_id: Optional[Any] = Field(None, alias="categoryId")
    name: str
    price_modification_type: int = Field(alias="priceModificationType")
    price_modification: float = Field(alias="priceModification")
    groups: List[CSGroupModel]


class BaseComboModel(BaseModel):
    combo_specifications: List[ComboSpecificationModel] = Field(alias="comboSpecifications")
    combo_categories: List[IdNameModel] = Field(alias="comboCategories")


class BaseComboCalculateModel(BaseModel):
    price: float
    incorrectly_filled_groups: List[str] = Field(alias="incorrectlyFilledGroups")


class BaseOrderByTableModel(BaseModel):
    pass


class EIEmployeeModel(BaseModel):
    id: str
    first_name: Optional[str] = Field(None, alias='firstName')
    middle_name: Optional[str] = Field(None, alias='middleName')
    last_name: Optional[str] = Field(None, alias='lastName')
    email: Optional[str] = None
    phone: Optional[str] = None
    cell_phone: Optional[str] = Field(None, alias="cellPhone")


class BaseEInfoModel(BaseResponseModel):
    employee_info: EIEmployeeModel = Field(alias="employeeInfo")


class TypeRCI(Enum):
    phone = 'phone'
    card_track = 'cardTrack'
    card_number = 'cardNumber'
    email = 'email'
    id = 'id'


class CardCIModel(BaseModel):
    id: str
    track: str
    number: str
    valid_to_date: Optional[str] = Field(None, alias='validToDate')


class CategoriesCIModel(IdNameModel):
    is_active: bool = Field(alias="isActive")
    is_default_for_new_guests: bool = Field(alias="isDefaultForNewGuests")


class WalletBalanceCIModel(IdNameModel):
    type: int
    balance: float


class CustomerInfoModel(BaseModel):
    id: str
    referrer_id: Optional[str] = Field(None, alias='referrerId')
    name: Optional[str] = None
    surname: Optional[str] = None
    middle_name: Optional[str] = Field(None, alias="middleName")
    comment: Optional[str] = None
    phone: Optional[str] = None
    culture_name: Optional[str] = Field(None, alias="cultureName")
    birthday: Optional[str] = None
    email: Optional[str] = None
    sex: int
    consent_status: int = Field(alias="consentStatus")
    anonymized: bool
    cards: Optional[List[CardCIModel]] = None
    categories: Optional[List[CategoriesCIModel]] = None
    wallet_balances: Optional[List[WalletBalanceCIModel]] = Field(None, alias="walletBalances")
    user_data: Optional[str] = Field(None, alias="userData")
    shouldReceivePromoActionsInfo: Optional[bool] = Field(None, alias="shouldReceivePromoActionsInfo")
    shouldReceiveLoyaltyInfo: Optional[bool] = Field(None, alias="shouldReceiveLoyaltyInfo")
    shouldReceiveOrderStatusInfo: Optional[bool] = Field(None, alias="shouldReceiveOrderStatusInfo")
    personalDataConsentFrom: Optional[str] = Field(None, alias="personalDataConsentFrom")
    personalDataConsentTo: Optional[str] = Field(None, alias="personalDataConsentTo")
    personalDataProcessingFrom: Optional[str] = Field(None, alias="personalDataProcessingFrom")
    personalDataProcessingTo: Optional[str] = Field(None, alias="personalDataProcessingTo")
    isDeleted: Optional[bool] = Field(None, alias="isDeleted")


class CustomerCreateOrUpdateModel(BaseModel):
    id: str


class CustomerProgramAddResponse(BaseModel):
    user_wallet_id: str = Field(alias="userWalletId")


class ItemsTerminalGroupStopListResponse(BaseModel):
    balance: Decimal
    product_id: str = Field(alias="productId")
    size_id: Optional[str] = Field(None, alias="sizeId")


class ItemsTerminalGroupStopListsResponse(BaseModel):
    terminal_group_id: Optional[str] = Field(None, alias="terminalGroupId")
    items: Optional[List[ItemsTerminalGroupStopListResponse]] = None


class TerminalGroupStopListsResponse(BaseModel):
    organization_id: str = Field(alias='organizationId')
    items: Optional[List[ItemsTerminalGroupStopListsResponse]] = None


class StopListsResponse(BaseResponseModel):
    terminal_group_stop_lists: List[TerminalGroupStopListsResponse] = Field(alias="terminalGroupStopLists")


class RejectedItemsCSLResponse(BaseModel):
    balance: Decimal
    product_id: str = Field(alias="productId")
    size_id: Optional[str] = Field(None, alias="sizeId")


class CheckStopListsResponse(BaseResponseModel):
    rejected_items: Optional[List[RejectedItemsCSLResponse]] = Field(None, alias="rejectedItems")


class WalletHoldResponse(BaseModel):
    transaction_id: str = Field(alias="transactionId")


# Models for WebHook
from datetime import datetime


class ErrorInfo(BaseModel):
    code: str
    message: Optional[str] = None
    additional_data: Optional[Any] = Field(None, alias="additionalData")
    error_reason: Optional[str] = Field(None, alias="errorReason")


class ExternalData(BaseModel):
    key: str
    value: str


# TODO(kebrick): Classes for order status
class OrderStatus(str, Enum):
    unconfirmed = "Unconfirmed"
    wait_cooking = "WaitCooking"
    ready_for_cooking = "ReadyForCooking"
    cooking_started = "CookingStarted"
    cooking_completed = "CookingCompleted"
    waiting = "Waiting"
    on_way = "OnWay"
    delivered = "Delivered"
    closed = "Closed"
    cancelled = "Cancelled"


class LoyaltyInfoModel(BaseModel):
    coupon: Optional[str] = None
    applied_manual_conditions: Optional[List[str]] = Field(None, alias="appliedManualConditions")


class WHDeliveryOrder(CreatedDeliveryOrderModel):
    when_cooking_completed: Optional[datetime] = Field(None, alias="whenCookingCompleted")
    moved_to_delivery_id: Optional[str] = Field(None, alias="movedToDeliveryId")
    moved_to_terminal_group_id: Optional[str] = Field(None, alias="movedToTerminalGroupId")
    moved_to_organization_id: Optional[str] = Field(None, alias="movedToOrganizationId")
    menuId: Optional[str] = Field(None, alias="menuId")
    delivery_zone: Optional[str] = Field(None, alias="deliveryZone")
    estimated_time: Optional[datetime] = Field(None, alias="estimatedTime")
    is_asap: Optional[bool] = Field(None, alias="isAsap")
    when_packed: Optional[datetime] = Field(None, alias="whenPacked")
    loyalty_info: Optional[LoyaltyInfoModel] = Field(None, alias="loyaltyInfo")
    external_data: Optional[List[ExternalData]] = Field(None, alias="externalData")


# Models for TableOrder
class OrderItemComboInformationTableModel(OrderItemComboInformationModel):
    group_name: Optional[str] = Field(None, alias="groupName")


class CombosItemTableOrderModel(CombosItemOrderModel):
    size: Optional[IdNameModel] = None


class PaymentItemTableOrderModel(PaymentItemOrderModel):
    is_prepay: Optional[bool] = Field(None, alias="isPrepay")


class TipsItemTableOrderModel(TipsItemOrderModel):
    is_prepay: Optional[bool] = Field(None, alias="isPrepay")


class SelectivePositionWithSumModel(BaseModel):
    position_id: str = Field(alias="positionId")
    sum: float


class DiscountsItemTableOrderModel(DiscountsItemOrderModel):
    selective_positions_with_sum: Optional[List[SelectivePositionWithSumModel]] = Field(
        None, alias="selectivePositionsWithSum"
    )


class OrderProductItemTableModel(BaseModel):
    type: str
    status: str
    deleted: Optional[OrderItemDeletedModel] = None
    amount: float
    comment: Optional[str] = None
    when_printed: Optional[str] = Field(None, alias="whenPrinted")
    size: Optional[IdNameModel] = None
    combo_information: Optional[OrderItemComboInformationTableModel] = Field(None, alias="comboInformation")


class SplitOrderBetweenCashRegisters(str, Enum):
    disabled = "Disabled"
    enabled = "Enabled"
    enabledByTable = "EnabledByTable"


class WHTableOrder(BaseModel):
    table_ids: Optional[List[str]] = Field(None, alias="tableIds")
    customer: Optional[CustomerModel] = None
    phone: Optional[str] = None
    status: str
    when_created: str = Field(alias="whenCreated")
    waiter: Optional[OrderDetailWaiterModel] = None
    tab_name: Optional[str] = Field(None, alias="tabName")
    split_order_between_cash_registers: Optional[SplitOrderBetweenCashRegisters] = Field(
        None, alias="splitOrderBetweenCashRegisters"
    )
    menu_id: Optional[str] = Field(None, alias="menuId")
    price_category: Optional[IdNameModel] = Field(None, alias="priceCategory")
    sum: float
    number: int
    source_key: Optional[str] = Field(None, alias="sourceKey")
    when_bill_printed: Optional[str] = Field(None, alias="whenBillPrinted")
    when_closed: Optional[str] = Field(None, alias="whenClosed")
    conception: Optional[ConceptionOrderModel] = None
    guests_info: GuestsInfoOrderModel = Field(alias="guestsInfo")
    items: List[OrderProductItemTableModel]
    combos: Optional[List[CombosItemTableOrderModel]] = None
    payments: Optional[List[PaymentItemTableOrderModel]] = None
    tips: Optional[List[TipsItemTableOrderModel]] = None
    discounts: Optional[List[DiscountsItemTableOrderModel]] = None
    order_type: Optional[CDOrderTypeModel] = Field(None, alias="orderType")
    terminal_group_id: str = Field(alias="terminalGroupId")
    processed_payments_sum: Optional[int] = Field(None, alias="processedPaymentsSum")
    loyalty_info: Optional[LoyaltyInfoModel] = Field(None, alias="loyaltyInfo")
    external_data: Optional[List[ExternalData]] = Field(None, alias="externalData")


class TerminalGroupStopListsEventInfoModel(BaseModel):
    id: Optional[str] = Field(None, alias="id")
    is_full: Optional[bool] = Field(None, alias="isFull")

class EventInfoStopList(BaseModel):
    terminal_groups_stop_lists_updates: Optional[List[TerminalGroupStopListsEventInfoModel]] = Field(
        None, alias="terminalGroupsStopListsUpdates"
    )

class EventInfo(BaseModel):
    id: str = Field("", alias="id")
    pos_id: Optional[str] = Field(None, alias="posId")
    external_number: Optional[str] = Field(None, alias="externalNumber")
    organization_id: str = Field("", alias="organizationId")
    timestamp: Optional[int] = Field(None, alias="timestamp")
    creation_status: str = Field("", alias="creationStatus")
    error_info: Optional[ErrorInfo] = Field(None, alias="errorInfo")
    order: Optional[WHDeliveryOrder] = Field(None, alias="order")


class EventInfoTableOrder(BaseModel):
    id: str = Field("", alias="id")
    pos_id: Optional[str] = Field(None, alias="posId")
    external_number: Optional[str] = Field(None, alias="externalNumber")
    organization_id: str = Field("", alias="organizationId")
    timestamp: Optional[int] = Field(None, alias="timestamp")
    creation_status: str = Field("", alias="creationStatus")
    error_info: Optional[ErrorInfo] = Field(None, alias="errorInfo")
    order: Optional[WHTableOrder] = Field(None, alias="order")


# Models for Reserve
class ReserveCustomerModel(BaseModel):
    type: Optional[str] = None


class ReserveStatus(str, Enum):
    new = "New"
    confirmed = "Confirmed"
    cancelled = "Cancelled"
    started = "Started"
    closed = "Closed"


class CancelReason(str, Enum):
    client_not_appeared = "ClientNotAppeared"
    other = "Other"


class ReserveOrderModel(BaseModel):
    menu_id: Optional[str] = Field(None, alias="menuId")
    sum: float
    number: int
    source_key: Optional[str] = Field(None, alias="sourceKey")
    when_bill_printed: Optional[str] = Field(None, alias="whenBillPrinted")
    when_closed: Optional[str] = Field(None, alias="whenClosed")
    conception: Optional[ConceptionOrderModel] = None
    guests_info: GuestsInfoOrderModel = Field(alias="guestsInfo")
    items: List[OrderProductItemTableModel]
    combos: Optional[List[CombosItemTableOrderModel]] = None
    payments: Optional[List[PaymentItemTableOrderModel]] = None
    tips: Optional[List[TipsItemTableOrderModel]] = None
    discounts: Optional[List[DiscountsItemTableOrderModel]] = None
    order_type: Optional[CDOrderTypeModel] = Field(None, alias="orderType")
    terminal_group_id: str = Field(alias="terminalGroupId")
    processed_payments_sum: Optional[int] = Field(None, alias="processedPaymentsSum")
    loyalty_info: Optional[LoyaltyInfoModel] = Field(None, alias="loyaltyInfo")
    external_data: Optional[List[ExternalData]] = Field(None, alias="externalData")


class ReserveModel(BaseModel):
    customer: Optional[ReserveCustomerModel] = None
    guests_count: int = Field(alias="guestsCount")
    comment: Optional[str] = None
    duration_in_minutes: int = Field(alias="durationInMinutes")
    should_remind: bool = Field(alias="shouldRemind")
    status: Optional[str] = None
    cancel_reason: Optional[str] = Field(None, alias="cancelReason")
    table_ids: Optional[List[str]] = Field(None, alias="tableIds")
    estimated_start_time: Optional[str] = Field(None, alias="estimatedStartTime")
    guests_coming_time: Optional[str] = Field(None, alias="guestsComingTime")
    phone: Optional[str] = None
    event_type: Optional[str] = Field(None, alias="eventType")
    order: Optional[ReserveOrderModel] = None


class EventInfoReserve(BaseModel):
    id: str = Field("", alias="id")
    external_number: Optional[str] = Field(None, alias="externalNumber")
    organization_id: str = Field("", alias="organizationId")
    timestamp: Optional[int] = Field(None, alias="timestamp")
    creation_status: str = Field("", alias="creationStatus")
    error_info: Optional[ErrorInfo] = Field(None, alias="errorInfo")
    is_deleted: bool = Field(alias="isDeleted")
    reserve: Optional[ReserveModel] = None


class EventInfoPersonalShift(BaseModel):
    id: str = Field("", alias="id")
    role_id: str = Field("", alias="roleId")
    opened: bool
    terminal_group_id: str = Field("", alias="terminalGroupId")


class WebHookDeliveryOrderEventInfoModel(BaseModel):
    event_type: str = Field('', alias="eventType")
    event_time: Optional[datetime] = Field(None, alias="eventTime")
    organization_id: str = Field("", alias="organizationId")
    correlation_id: str = Field("", alias="correlationId")
    event_info: Optional[Union[EventInfo, EventInfoStopList, EventInfoTableOrder, EventInfoReserve, EventInfoPersonalShift]] = Field(None, alias="eventInfo")
