import flatbuffers

import flatbuffers_gen.groceryfb.FBItem as FBItem
import flatbuffers_gen.groceryfb.FBInvToRobots as FBInvToRobots
import flatbuffers_gen.groceryfb.FBInvToAnalytics as FBInvToAnalytics


def build_inv_to_robot(request_id: str, order_type: int, customer_id: str, supplier_id: str,
                       aisle: str, items):
    b = flatbuffers.Builder(1024)

    rid = b.CreateString(request_id)
    cid = b.CreateString(customer_id or "")
    sid = b.CreateString(supplier_id or "")
    ais = b.CreateString(aisle)

    item_offsets = []
    for it in items:
        nm = b.CreateString(it.name)
        FBItem.FBItemStart(b)
        FBItem.FBItemAddName(b, nm)
        FBItem.FBItemAddQuantity(b, int(it.quantity))
        item_offsets.append(FBItem.FBItemEnd(b))

    FBInvToRobots.FBInvToRobotsStartItemsVector(b, len(item_offsets))
    for off in reversed(item_offsets):
        b.PrependUOffsetTRelative(off)
    items_vec = b.EndVector()

    FBInvToRobots.FBInvToRobotsStart(b)
    FBInvToRobots.FBInvToRobotsAddRequestId(b, rid)
    FBInvToRobots.FBInvToRobotsAddOrderType(b, order_type)
    FBInvToRobots.FBInvToRobotsAddCustomerId(b, cid)
    FBInvToRobots.FBInvToRobotsAddSupplierId(b, sid)
    FBInvToRobots.FBInvToRobotsAddItems(b, items_vec)
    FBInvToRobots.FBInvToRobotsAddAisle(b, ais)
    root = FBInvToRobots.FBInvToRobotsEnd(b)

    b.Finish(root)
    return bytes(b.Output())


def build_inv_to_analytics(request_id: str, order_type: int, outcome: int, latency_ms: int):
    b = flatbuffers.Builder(256)
    rid = b.CreateString(request_id)

    FBInvToAnalytics.FBInvToAnalyticsStart(b)
    FBInvToAnalytics.FBInvToAnalyticsAddRequestId(b, rid)
    FBInvToAnalytics.FBInvToAnalyticsAddOrderType(b, order_type)
    FBInvToAnalytics.FBInvToAnalyticsAddOutcome(b, outcome)
    FBInvToAnalytics.FBInvToAnalyticsAddLatencyMs(b, int(latency_ms))
    root = FBInvToAnalytics.FBInvToAnalyticsEnd(b)

    b.Finish(root)
    return bytes(b.Output())
