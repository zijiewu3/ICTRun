import logging
import time
import subprocess
from typing import TypedDict
from filetype import ScriptNameAndArgs
 
from intersect_sdk import (
    HierarchyConfig,
    IntersectBaseCapabilityImplementation,
    IntersectEventDefinition,
    IntersectService,
    IntersectServiceConfig,
    default_intersect_lifecycle_loop,
    intersect_message,
    intersect_event,
    intersect_status,
)
 
#from driver import PLDMonitorDriver

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TriggerConfig = {"time_delta_seconds" : 1}
from types import SimpleNamespace
TriggerConfig = SimpleNamespace(**TriggerConfig)
 
class TriggerCapability(IntersectBaseCapabilityImplementation):
    """
    Capability for regular collection of data from a facility as part of the SoilCosms automated workflow.
    """

    # This is required by INTERSECT but otherwise not used
    intersect_sdk_capability_name = "AFM-Trigger"

    def __init__(self, config: TriggerConfig):
        super().__init__()
        #self._driver = PLDMonitorDriver(config=config)
        #self._driver.startup()

    def after_service_startup(self) -> None:
        """Initialize the thread to regularly take measurements and create events."""

        # Start the periodic observation thread
        self.obs_thread = threading.Thread(
            target=self.make_observation,
            daemon=True,
            name="obs_thread",
        )
        self.obs_thread.start()

    @intersect_status()
    def status(self) -> str:
        """
        Return the status Up at all times, as service is never unavailable when running.

        Return:
            String 'Up' for the INTERSECT up status.
        """
        return "Up"

    @intersect_message(
        events={"observation_made": IntersectEventDefinition(event_type=str)}
    )
    def trigger_script(self, script_name_and_args: ScriptNameAndArgs) -> str:
        """Check file queue for new data."""
        
        logger.info("INTERSECT::trigger_script")
        with open("function_whitelist.txt", 'r') as file:
            whitelist = [line.strip() for line in file]
        script_name = script_name_and_args.script_name
        script_str_arg = script_name_and_args.script_str_arg
        script_int_arg = script_name_and_args.script_int_arg
        script_float_arg = script_name_and_args.script_float_arg
        logger.info("Attempting to trigger: " + script_name)
        #logger.info(script_str_arg)
        #logger.info(script_int_arg)
        #logger.info(script_float_arg)

        #only pass the variables if it wants it!
        if script_name in whitelist:
            subprocess.run(["python", 'scripts/'+script_name,
                            str(script_str_arg), str(script_int_arg), str(script_float_arg)], check=True)
            return "Function has Run: "+script_name
        else:
            return "No Function Run!"

if __name__ == '__main__':
    """
    step one: create configuration class, which handles validation - see the IntersectServiceConfig class documentation for more info
 
    In most cases, everything under from_config_file should come from a configuration file, command line arguments, or environment variables.
    """
    from_config_file = {
        'brokers': [
            {
                 'username': 'postman',
                 'password': 'ZTQ0YjljYTk0MTBj',
                 'port': 30011,
                 'host': '10.64.197.4',
                 'protocol': 'mqtt3.1.1',
            },
        ],
    }
 
    config = IntersectServiceConfig(
        hierarchy=HierarchyConfig(
            organization='hello-organization',
            facility='hello-facility',
            system='hello-system',
            subsystem='hello-subsystem',
            service='hello-service',
        ),
        **from_config_file,
    )
 
    """
    step two - create your own capability implementation class.
 
    You have complete control over how you construct this class, as long as it has decorated functions with
    @intersect_message and @intersect_status, and that these functions are appropriately type-annotated.
    """
    #capability = PLDMonitorCapability(config = PLDConfig)
    capability = TriggerCapability(config = TriggerConfig)
 
    """
    step three - create service from both the configuration and your own capability
    """
    service = IntersectService([capability], config)
 
    """
    step four - start lifecycle loop. The only necessary parameter is your service.
    with certain applications (i.e. REST APIs) you'll want to integrate the service in the existing lifecycle,
    instead of using this one.
    In that case, just be sure to call service.startup() and service.shutdown() at appropriate stages.
    """
    logger.info('Starting hello_service, use Ctrl+C to exit.')
    default_intersect_lifecycle_loop(
        service,
    )
 
    """
    Note that the service will run forever until you explicitly kill the application (i.e. Ctrl+C)
    """