import inspect


def get_concrete_subclasses(cls):
	"""Map agent names to the concrete subclasses of cls that can be used.

	Abstract classes are left out, and so are agents that need a module
	that is not installed (see AgentBase.required_modules).
	"""
	return {
		subclass.get_agent_name(): subclass
		for subclass in _get_all_subclasses(cls)
		if not inspect.isabstract(subclass)
		and getattr(subclass, "is_available", _always_available)()
	}


def _always_available():
	return True


def _get_all_subclasses(cls):
	return [
		subclass
		for child in cls.__subclasses__()
		for subclass in [child, *_get_all_subclasses(child)]
	]

