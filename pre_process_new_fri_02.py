import pandas as pd
from datetime import datetime
import boto3
import io
import json
import sys
from sklearn.impute import SimpleImputer
import boto3
from sklearn.preprocessing import LabelEncoder, MinMaxScaler,StandardScaler,RobustScaler

def edit_files(bucket_name,folders,output_bucket):
	s3 = boto3.client('s3')
	for folder in folders:
		pages = s3.list_objects_v2(Bucket=bucket_name, Prefix=folder)
		for file in pages.get('Contents',[]):
			if file['Key'].endswith('/'):
				continue
			file_name = file['Key'].split('/')[-1]
			obj = s3.get_object(Bucket=bucket_name, Key=file['Key'])
			obj_data = obj['Body'].read()
			df = pd.read_csv(io.BytesIO(obj_data))
			to_be = ['System.Correlation.@ActivityID','System.Correlation.@RelatedActivityID','UserData.LogFileCleared.@xmlns','UserData.LogFileCleared.BackupPath','UserData.AddServiceID.@xmlns','@xmlns','System.Keywords','EventData.Binary', 'EventData','0','System.Provider.@EventSourceName','@Name','#text','EventData.Data.@Name','EventData.Data.#text','UserData.AddServiceID.DriverFileName','UserData.AddServiceID.DeviceInstanceID','UserData.AddServiceID.PrimaryService','UserData.AddServiceID.UpdateService','UserData.AddServiceID.AddServiceStatus','UserData.InstallDeviceID.@xmlns','UserData.InstallDeviceID.DriverName','UserData.InstallDeviceID.DriverVersion','UserData.InstallDeviceID.DriverProvider','UserData.InstallDeviceID.DeviceInstanceID','UserData.InstallDeviceID.SetupClass','UserData.InstallDeviceID.RebootOption','UserData.InstallDeviceID.UpgradeDevice','UserData.InstallDeviceID.IsDriverOEM','UserData.InstallDeviceID.InstallStatus','UserData.InstallDeviceID.DriverDescription','UserData.InitChannelLoggingFailure.@xmlns','UserData.InitChannelLoggingFailure.Error.@Code','UserData.InitChannelLoggingFailure.ChannelPath','UserData.InitChannelMovedCorruptLog.@xmlns','UserData.InitChannelMovedCorruptLog.ChannelPath','UserData.MemoryExhaustionInfo.@xmlns','UserData.MemoryExhaustionInfo.SystemInfo.SystemCommitLimit','UserData.MemoryExhaustionInfo.SystemInfo.SystemCommitCharge','UserData.MemoryExhaustionInfo.SystemInfo.ProcessCommitCharge','UserData.MemoryExhaustionInfo.SystemInfo.PagedPoolUsage','UserData.MemoryExhaustionInfo.SystemInfo.PhysicalMemorySize','UserData.MemoryExhaustionInfo.SystemInfo.PhysicalMemoryUsage','UserData.MemoryExhaustionInfo.SystemInfo.NonPagedPoolUsage','UserData.MemoryExhaustionInfo.SystemInfo.Processes','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_1.TypeInfo','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_2.TypeInfo','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_3.TypeInfo','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_4.TypeInfo','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_5.TypeInfo','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.Name','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.ID','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.CreationTime','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.CommitCharge','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.HandleCount','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.Version','UserData.MemoryExhaustionInfo.ProcessInfo.Process_6.TypeInfo','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_1.Name','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_1.PoolUsed','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_2.Name','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_2.PoolUsed','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_3.Name','UserData.MemoryExhaustionInfo.PagedPoolInfo.Tag_3.PoolUsed','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_1.Name','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_1.PoolUsed','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_2.Name','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_2.PoolUsed','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_3.Name','UserData.MemoryExhaustionInfo.NonPagedPoolInfo.Tag_3.PoolUsed','UserData.MemoryExhaustionInfo.ExhaustionEventInfo.Time','UserData.UMDFDeviceInstallBegin.@version','UserData.UMDFDeviceInstallBegin.@xmlns:auto-ns2','UserData.UMDFDeviceInstallBegin.@xmlns','UserData.UMDFDeviceInstallBegin.DeviceId','UserData.UMDFServiceInstall.@upgrade','UserData.UMDFServiceInstall.@xmlns:auto-ns2','UserData.UMDFServiceInstall.@xmlns','UserData.UMDFServiceInstall.Service.@clsid','UserData.UMDFServiceInstall.Service.@name','UserData.UMDFServiceInstall.MinimumFxVersion','UserData.UMDFDeviceInstallEnd.@xmlns:auto-ns2','UserData.UMDFDeviceInstallEnd.@xmlns','UserData.UMDFDeviceInstallEnd.FinalStatus','UserData.updatelist.@xmlns','UserData.InitChannelPublisherEnableFailure.@xmlns','UserData.InitChannelPublisherEnableFailure.Error.@Code','UserData.InitChannelPublisherEnableFailure.ChannelPath','UserData.InitChannelPublisherEnableFailure.PublisherGuid']
			columns_to_drop_existing = [col for col in to_be if col in df.columns]
			df = df.rename(columns={'Unnamed: 0':'Machine'})
			df.drop(columns = columns_to_drop_existing,inplace = True)


			imputer = SimpleImputer(strategy='constant', fill_value='missing')
			df = pd.DataFrame(imputer.fit_transform(df), columns=df.columns)
			df['intru_folder'] = 1

			 
			victim_file_name = ['EC2AMAZ-O4EL3NG-172.31.69.10.csv', 'EC2AMAZ-O4EL3NG-172.31.69.23.csv' , 'EC2AMAZ-O4EL3NG-172.31.69.17.csv', 'EC2AMAZ-O4EL3NG-172.31.69.14.csv', 'EC2AMAZ-O4EL3NG-172.31.69.12.csv', 'EC2AMAZ-O4EL3NG-172.31.69.8.csv', 'EC2AMAZ-O4EL3NG-172.31.69.6.csv', 'EC2AMAZ-O4EL3NG-172.31.69.26.csv', 'EC2AMAZ-O4EL3NG-172.31.69.29.csv', 'EC2AMAZ-O4EL3NG-172.31.69.30.csv')]
			if file_name in victim_file_name:
				df['intrusion_status'] = 1
			else:
				df['intrusion_status'] = 0

			scaler = StandardScaler()
			df['System.TimeCreated.@SystemTime'] = df['System.TimeCreated.@SystemTime'].str.split('.').str[0]
			df['timedata'] = pd.to_datetime(df['System.TimeCreated.@SystemTime'])

			df['Year'] = pd.to_datetime(df['System.TimeCreated.@SystemTime'], unit='s').dt.year
			rem_year = df['Year'] != 2015
			df = df[rem_year]
			df.drop(columns =['Year'],axis=1,inplace=True)

			columns_to_hot_encode=['System.Task','System.Channel','System.Computer','System.Security.@UserID','EventData.@Name']


			for column in columns_to_hot_encode:
				if column in df.columns:
					dummies = pd.get_dummies(df[column], prefix=column, drop_first=True)
					dummies = dummies.astype(int)  
					df = pd.concat([df, dummies], axis=1)
					df.drop(columns=[column], inplace=True)


			columns_to_label_encode=['UserData.AddServiceID.ServiceName','UserData.LogFileCleared.SubjectDomainName','UserData.LogFileCleared.Channel','System.Execution.@ThreadID','System.Execution.@ProcessID','UserData.updatelist.#text','System.Provider.@Name','System.Provider.@Guid','System.EventID.@Qualifiers','System.EventID.#text','System.Level','System.Version','System.Opcode','System.EventRecordID','System.Keywords','UserData.LogFileCleared.SubjectUserName']

			label_encoder = LabelEncoder()
			for column in columns_to_label_encode:
				if column in df.columns:
					df[column] = df[column].astype(str)
					df[column] = label_encoder.fit_transform(df[column])
					



			relevant_columns = [col for col in df.columns if 'missing' in col]
			df.drop(columns=relevant_columns,axis=1,inplace=True)
			df.drop(columns=['System.TimeCreated.@SystemTime'], axis=1, inplace=True)






			edited_data = df.to_csv(index=False) 
			buffer_to_upload = io.BytesIO(edited_data.encode())
			edited_key = f"{folder.rstrip('/')}/{folder.rstrip('/')}_{file_name}"
			s3.put_object(Body=buffer_to_upload, Bucket=output_bucket, Key=edited_key)



if __name__ == "__main__":

        bucket_name='csv-files-rr-original'
        folders=['Friday-02-03-2018/']
        output_bucket='csv-evtx-only'
        edit_files(bucket_name,folders,output_bucket)
