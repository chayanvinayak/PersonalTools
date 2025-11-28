import json

try:
    import AlienbrainMaya
    reload(AlienbrainMaya)
except ImportError:
    print 'WARNING: AlienbrainMaya module not found - some functionality may be broken.'

import res
import gson

reload(gson)


def getUsersData ():
    AlienbrainMaya.getLatest(res.file_data_users)
    return gson.getJSONFile(res.file_data_users)

def putUsersData (data):
    '''
    INTERNAL USE ONLY. Do NOT call this function!
    '''
    AlienbrainMaya.checkOutFile(res.file_data_users)
    gson.putJSONFile(res.file_data_users, data)
    AlienbrainMaya.checkInFile(res.file_data_users)

def ensureUser ():
    users = getUsersData()
    user = res.name_user
    if user in users:
        return users[user]
    users[user] = {'firstName':None, 'lastName':None}
    putUsersData(users)
    users = getUsersData()
    if user in users:
        return users[user]
    raise IOError, 'could not add user "%s" to users file' % user

