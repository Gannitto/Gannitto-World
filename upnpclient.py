import sys
import os

if "ANDROID_ARGUMENT" in os.environ:
	class UpnpError(Exception):
		pass

	def discover(timeout=2):
		# На Android возвращаем пустой список устройств (UPnP недоступен)
		return []
else:
	_current_dir = os.path.dirname(os.path.abspath(__file__))
	_saved_path = list(sys.path)
	try:
		sys.path = [p for p in sys.path if os.path.abspath(p) != _current_dir]
		from upnpclient import *  # noqa: F401, F403
	except ImportError:
		class UpnpError(Exception):
			pass

		def discover(timeout=2):
			return []
	finally:
		sys.path = _saved_path

