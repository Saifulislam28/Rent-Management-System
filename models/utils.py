from odoo.exceptions import ValidationError

def check_plan_limit(user,model_obj,limit_field,error_msg,owner_field="user_id"):
    if user.plan_id:
        limit = getattr(user.plan_id,limit_field)
        if limit != 0:
            existing_count = model_obj.search_count([(owner_field, '=', user.id)])
            if existing_count >= limit:
                raise ValidationError(error_msg.format(limit=limit,plan=user.plan_id.name))