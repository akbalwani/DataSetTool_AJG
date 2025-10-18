import os
from dotenv import load_dotenv

import json,csv,copy,time
from urllib.parse import quote
import sys
import requests
import urllib3 
import datetime,threading
from requests_toolbelt.utils import dump 
# from logger.log_help import logger.info

import logging
logger = logging.getLogger(__name__)

load_dotenv()
log = os.getenv("logs")
logFile = log+"/script.log"
logging.basicConfig(
    filename=logFile,
    format="%(asctime)s - %(levelname)-5s - %(message)s",
    level=logging.INFO,  # <<--- Change  this to enable DEBUG
    datefmt='%Y-%m-%d %H:%M:%S')
# log = os.getenv("logs")
# logfile = f'{log}/script.log'
# # log = config.get(tier, 'LOGMAIN')
# logging.basicConfig(
#     filename=log,
#     format="%(asctime)s - %(levelname)-5s - %(message)s",
#     level=logging.INFO,  # <<--- Change  this to enable DEBUG
#     datefmt='%Y-%m-%d %H:%M:%S')

from urllib3.exceptions import InsecureRequestWarning
urllib3.disable_warnings()

def stLogin(basicAuth,url, session,referer=None):
    '''
    arguments needed:
      auth as HTTPBasicAuth("admin", "admin")
      StURL like: https://10.129.144.241:444/api/v2.0/
      empty session object
    Returns:
      response 
      session object to be reused
      Request headers.


    '''
    
    # url = stUrl + 'myself'
    # headers = default_header

    authString = 'Basic ' + basicAuth
    

    headers = {'Referer': referer,
               'Accept': 'application/json',
               'Authorization': authString}
    # headers.update({"somethingRandom":"not so random"})
    if referer is not None:
        headers.update({'Referer':referer})
    
    stTimeout = 100
    
    
    try:
        response = session.post(url ,headers=headers, verify=False, timeout=stTimeout)
        response.raise_for_status()
        debug = dump.dump_response(response)
        logging.debug(debug.decode('utf-8'))
    except requests.ConnectionError as ec:
        print('I cannot connect to ' + url + ' ' + str(ec))
        sys.exit(1)
    except requests.exceptions.HTTPError as eh:
        print('HTTP Error ' + str(eh))
        sys.exit(1)
    except requests.exceptions.Timeout as et:
        print('Timeout Error:' + str(et))
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print('Unknown Error ' + str(e))
        sys.exit(1)
    else:
        
       
        logger.info('Session Mgt Login using /myself: SUCCESS')
        logger.info(response.json())
        logger.info(response)

        return session,response,headers

def PatchGeneric(csrfToken, referer,sturl,session,timeout,postreq):
    # url = sturl+"routes/"+routeID
    logger.info(f"url to be used : {sturl} ")
    logger.info(f"and patch json is: {postreq}")
    headers = {'Referer': referer,
               'Accept': 'application/json',
               'Content-Type' :'application/json',
               'csrfToken' : csrfToken}
    try:
        response = session.patch(sturl,json=postreq , headers=headers, verify=False, timeout=timeout)
        debug = dump.dump_response(response)
        logging.debug(debug.decode('utf-8'))
    except requests.ConnectionError as ec:
        print('I cannot connect to ' + sturl + ' ' + str(ec))
        sys.exit(1)
    except requests.exceptions.HTTPError as eh:
        print('HTTP Error' + str(eh))
        sys.exit(1)
    except requests.exceptions.Timeout as et:
        print('Timeout Error:' + str(et))
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print('Unknown Error' + str(e))
        sys.exit(1)
    else:       
        # print(response.json())
        logger.info(f"request sent successfully, the response code is : {response.status_code}")
        return response
