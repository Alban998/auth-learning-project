def test_users_route_module_importable():
    import app.api.routes.users  # noqa: F401
